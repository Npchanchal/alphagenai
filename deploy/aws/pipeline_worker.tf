# Separate Fargate worker for India/US coverage walks, S3 filing archive, and
# daily guidance review. Keeps the API task free for ALB latency (see main.tf).

variable "enable_pipeline_worker" {
  type        = bool
  default     = true
  description = "Run a dedicated ECS service for coverage walks + guidance review + archive."
}

variable "worker_cpu" {
  type        = number
  default     = 512
  description = "Pipeline worker task CPU units"
}

variable "worker_memory" {
  type        = number
  default     = 2048
  description = "Pipeline worker task memory (MiB)"
}

variable "worker_desired_count" {
  type    = number
  default = 1
}

resource "aws_cloudwatch_log_group" "worker" {
  count             = var.enable_pipeline_worker ? 1 : 0
  name              = "/ecs/${local.name_prefix}-worker"
  retention_in_days = var.log_retention_days
}

resource "aws_ecs_task_definition" "worker" {
  count                    = var.enable_pipeline_worker ? 1 : 0
  family                   = "${local.name_prefix}-worker"
  requires_compatibilities = ["FARGATE"]
  network_mode             = "awsvpc"
  cpu                      = var.worker_cpu
  memory                   = var.worker_memory
  execution_role_arn       = aws_iam_role.ecs_execution.arn
  task_role_arn            = aws_iam_role.ecs_task.arn

  runtime_platform {
    operating_system_family = "LINUX"
    cpu_architecture        = var.cpu_architecture
  }

  dynamic "volume" {
    for_each = var.enable_auth_efs && var.use_db_auth ? [1] : []
    content {
      name = "auth-data"
      efs_volume_configuration {
        file_system_id     = aws_efs_file_system.auth[0].id
        transit_encryption = "ENABLED"
        authorization_config {
          access_point_id = aws_efs_access_point.auth[0].id
          iam             = "ENABLED"
        }
      }
    }
  }

  container_definitions = jsonencode([
    {
      name      = "worker"
      image     = "${aws_ecr_repository.api.repository_url}:${var.image_tag}"
      essential = true
      command   = ["python", "-m", "app.jobs.pipeline_worker"]
      mountPoints = var.enable_auth_efs && var.use_db_auth ? [
        {
          sourceVolume  = "auth-data"
          containerPath = "/data"
          readOnly      = false
        }
      ] : []
      environment = concat(
        [
          { name = "INTELLENS_ENV", value = "aws" },
          { name = "INTELLENS_GUIDANCE_REVIEW", value = "1" },
          { name = "INTELLENS_INDIA_COVERAGE", value = "1" },
          { name = "INTELLENS_US_COVERAGE", value = "1" },
          { name = "INTELLENS_WORKER_REFRESH", value = "1" },
          { name = "INTELLENS_REFRESH_HOURS", value = "6" },
          { name = "INTELLENS_REFRESH_LIMIT", value = "30" },
          { name = "INTELLENS_GRIL", value = "1" },
          { name = "INTELLENS_GRIL_EXTENDED", value = "1" }
        ],
        var.use_db_auth ? [
          { name = "USE_DB_AUTH", value = "1" },
          { name = "AUTH_SQLITE_PATH", value = var.auth_sqlite_path }
        ] : [],
        var.enable_auth_efs && var.use_db_auth ? [
          { name = "INTELLENS_DATA_DIR", value = "/data/citealpha" },
          { name = "INTELLENS_FILING_LIVE", value = "1" },
          { name = "INTELLENS_FILING_FETCH_DAILY_CAP", value = "40000" },
          { name = "INTELLENS_FILING_DISCOVERY_DAILY_CAP", value = "10000" },
          { name = "INTELLENS_INDIA_COVERAGE_COHORT", value = "all" },
          { name = "INTELLENS_FILING_DISCOVERY_SINCE", value = "2019-01-01" },
          # Store-first catch-up: discover/ingest without model extract until lookback lands.
          { name = "INTELLENS_INDIA_COVERAGE_EXTRACT", value = "0" },
          { name = "INTELLENS_SEC_USER_AGENT", value = "CiteAlpha filings research ops@citealpha.com" },
          { name = "INTELLENS_EXTRACT_LLM_DAILY_CAP", value = "100000" },
          { name = "INTELLENS_LLM_RATE_PER_MIN", value = "200" },
          { name = "INTELLENS_DISCLOSURE_READ_WORKERS", value = "8" },
          { name = "INTELLENS_DISCLOSURE_SERVICE_TIER", value = "flex" },
          { name = "INTELLENS_DISCLOSURE_MODEL", value = "openai.gpt-oss-120b-1:0" },
          { name = "INTELLENS_BEDROCK_REGION", value = "ap-south-1" },
          { name = "MALLOC_ARENA_MAX", value = "2" },
          { name = "INTELLENS_WEB_SEARCH_DISCOVERY", value = "1" },
          { name = "INTELLENS_WEB_SEARCH_DAILY_CAP", value = "500" },
          { name = "INTELLENS_IR_CRAWL_DISCOVERY", value = "1" },
          { name = "INTELLENS_FILING_ARCHIVE_INTERVAL_SEC", value = "7200" }
        ] : [],
        var.intellens_public_url != "" ? [
          { name = "INTELLENS_PUBLIC_URL", value = var.intellens_public_url }
          ] : (
          var.domain_name != "" ? [
            { name = "INTELLENS_PUBLIC_URL", value = "https://${var.domain_name}" }
          ] : []
        ),
        var.gemini_api_key != "" ? [
          { name = "INTELLENS_LLM_BASE_URL", value = "https://generativelanguage.googleapis.com/v1beta/openai" },
          { name = "INTELLENS_LLM_MODEL", value = var.gemini_chat_model },
          { name = "INTELLENS_EMBED_MODEL", value = var.bedrock_api_key != "" ? "amazon.titan-embed-text-v2:0" : var.gemini_embed_model }
        ] : [],
        var.enable_index_bucket ? [
          { name = "INTELLENS_INDEX_S3_BUCKET", value = aws_s3_bucket.index[0].bucket },
          { name = "INTELLENS_INDEX_S3_PREFIX", value = "index" }
        ] : [],
        var.enable_filing_archive ? [
          { name = "INTELLENS_FILING_S3_NSE", value = aws_s3_bucket.filings["nse"].bucket },
          { name = "INTELLENS_FILING_S3_BSE", value = aws_s3_bucket.filings["bse"].bucket },
          { name = "INTELLENS_FILING_S3_INTL", value = aws_s3_bucket.filings["intl"].bucket }
        ] : [],
        local.ledger_digest_recipients != "" ? [
          { name = "INTELLENS_LEDGER_DIGEST", value = "1" },
          { name = "INTELLENS_LEDGER_DIGEST_TO", value = local.ledger_digest_recipients }
        ] : [],
        # Refresh POST needs the write key when Secrets Manager is off.
        var.intellens_api_key != "" && !local.secrets_enabled ? [
          { name = "INTELLENS_API_KEY", value = var.intellens_api_key }
        ] : []
      )
      secrets = local.secrets_enabled ? local.api_secret_refs : []
      logConfiguration = {
        logDriver = "awslogs"
        options = {
          awslogs-group         = aws_cloudwatch_log_group.worker[0].name
          awslogs-region        = var.aws_region
          awslogs-stream-prefix = "worker"
        }
      }
    }
  ])
}

resource "aws_ecs_service" "worker" {
  count           = var.enable_pipeline_worker ? 1 : 0
  name            = "${local.name_prefix}-worker"
  cluster         = aws_ecs_cluster.main.id
  task_definition = aws_ecs_task_definition.worker[0].arn
  desired_count   = var.worker_desired_count

  capacity_provider_strategy {
    capacity_provider = "FARGATE"
    weight            = 100
    base              = 1
  }

  network_configuration {
    subnets          = local.app_subnets
    security_groups  = [aws_security_group.ecs.id]
    assign_public_ip = true
  }

  depends_on = [
    aws_ecs_cluster_capacity_providers.main,
  ]
}

output "ecs_worker_service_name" {
  value = var.enable_pipeline_worker ? aws_ecs_service.worker[0].name : ""
}
