import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { api } from "../api/client";
import type { BlogPost } from "../types";

export function BlogPostPage() {
  const { slug } = useParams<{ slug: string }>();
  const [post, setPost] = useState<BlogPost | null>(null);

  useEffect(() => {
    if (slug) api.getBlogPost(slug).then(setPost);
  }, [slug]);

  if (!post) return <div className="loading-screen">Загрузка…</div>;

  return (
    <div className="page">
      <Link to="/blog" className="muted">
        ← Блог
      </Link>
      <article className="card" style={{ marginTop: "1rem" }}>
        <h1>{post.title}</h1>
        <div className="post-body">{post.body}</div>
      </article>
    </div>
  );
}
