import { Link } from "react-router-dom";
import Disclaimer from "../components/Disclaimer";
import HubSpotFormEmbed from "../components/HubSpotFormEmbed";
import { useI18n } from "../i18n";
import { listBlogPosts } from "../lib/blogPosts";
import { HUBSPOT_FORM_RESEARCH_BRIEF } from "../lib/hubspotForms";
import { PRODUCT_NAME } from "../lib/legal";

export default function BlogIndexPage() {
  const { t } = useI18n();
  const posts = listBlogPosts();

  return (
    <section className="blog-page" data-testid="blog-index">
      <p className="page-kicker">{t("ui.BlogIndexPage.kicker")}</p>
      <h1>{t("ui.BlogIndexPage.title")}</h1>
      <p className="muted lede">
        {t("ui.BlogIndexPage.lede", { product: PRODUCT_NAME })}
      </p>
      <Disclaimer />
      <div className="panel" data-testid="blog-research-brief" style={{ marginBottom: "1.5rem" }}>
        <h2 style={{ marginTop: 0 }}>{t("ui.HubSpotBrief.title")}</h2>
        <p className="muted">{t("ui.HubSpotBrief.lede")}</p>
        <HubSpotFormEmbed formId={HUBSPOT_FORM_RESEARCH_BRIEF} source="blog-brief" />
      </div>
      <ul className="blog-list">
        {posts.map((post) => (
          <li key={post.slug} className="blog-list-item">
            <Link to={`/blog/${post.slug}`} className="blog-list-link">
              <time dateTime={post.published}>{post.published}</time>
              <h2>{post.title}</h2>
              <p className="muted">{post.description}</p>
              <span className="blog-meta">
                {t("ui.BlogIndexPage.minutes", { n: post.readingMinutes })} · {post.tags.join(" · ")}
              </span>
            </Link>
          </li>
        ))}
      </ul>
    </section>
  );
}
