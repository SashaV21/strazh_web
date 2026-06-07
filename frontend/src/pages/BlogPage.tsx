import { FormEvent, useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api/client";
import { useAuth } from "../auth/AuthContext";
import type { BlogPost } from "../types";

export function BlogPage() {
  const { hasPermission, isAdmin } = useAuth();
  const canManage = isAdmin || hasPermission("content:manage");
  const [posts, setPosts] = useState<BlogPost[]>([]);
  const [q, setQ] = useState("");
  const [history, setHistory] = useState<string[]>([]);
  const [showForm, setShowForm] = useState(false);
  const [title, setTitle] = useState("");
  const [slug, setSlug] = useState("");
  const [body, setBody] = useState("");
  const [message, setMessage] = useState("");

  async function load(search?: string) {
    const data = await api.listBlogPosts(search);
    setPosts(data.items);
  }

  useEffect(() => {
    load();
    if (hasPermission("blog:read")) {
      api.blogSearchHistory().then(setHistory).catch(() => {});
    }
  }, [hasPermission]);

  function handleSearch(e: FormEvent) {
    e.preventDefault();
    load(q);
  }

  async function handleCreate(e: FormEvent) {
    e.preventDefault();
    await api.adminCreateBlogPost({ title, slug, body, published: true });
    setMessage("Запись создана");
    setTitle("");
    setSlug("");
    setBody("");
    setShowForm(false);
    await load(q);
  }

  async function handleDelete(post: BlogPost) {
    if (!confirm(`Удалить «${post.title}»?`)) return;
    await api.adminDeleteBlogPost(post.id);
    await load(q);
  }

  return (
    <div className="page">
      <div className="page-toolbar">
        <h1>Блог</h1>
        {canManage && (
          <button
            type="button"
            className="icon-btn"
            title="Добавить статью"
            onClick={() => setShowForm((v) => !v)}
          >
            +
          </button>
        )}
      </div>

      {canManage && showForm && (
        <form onSubmit={handleCreate} className="form card admin-inline-form">
          <label>
            Заголовок
            <input value={title} onChange={(e) => setTitle(e.target.value)} required />
          </label>
          <label>
            Адрес в ссылке (латиница, без пробелов)
            <input
              value={slug}
              onChange={(e) => setSlug(e.target.value)}
              placeholder="moj-material"
              required
            />
          </label>
          <label>
            Текст
            <textarea value={body} onChange={(e) => setBody(e.target.value)} rows={6} required />
          </label>
          <button type="submit" className="btn btn-primary">
            Сохранить
          </button>
        </form>
      )}
      {message && <p className="success">{message}</p>}

      <form onSubmit={handleSearch} className="search-bar">
        <input
          value={q}
          onChange={(e) => setQ(e.target.value)}
          placeholder="Найти материалы…"
        />
        <button type="submit" className="btn btn-primary">
          Искать
        </button>
      </form>
      {history.length > 0 && (
        <p className="muted">
          История: {history.slice(0, 5).join(" · ")}
        </p>
      )}
      <div className="card-list">
        {posts.map((p) => (
          <article key={p.id} className="card card-with-actions">
            {canManage && (
              <button
                type="button"
                className="icon-btn icon-btn-danger card-delete"
                title="Удалить"
                onClick={() => handleDelete(p)}
              >
                ×
              </button>
            )}
            <h2>
              <Link to={`/blog/${p.slug}`}>{p.title}</Link>
            </h2>
            <p className="muted">{p.body.slice(0, 160)}…</p>
          </article>
        ))}
      </div>
    </div>
  );
}
