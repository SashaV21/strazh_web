import { FormEvent, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../../api/client";

export function AdminBlogPage() {
  const [title, setTitle] = useState("");
  const [slug, setSlug] = useState("");
  const [body, setBody] = useState("");
  const [message, setMessage] = useState("");

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    await api.adminCreateBlogPost({ title, slug, body });
    setMessage("Запись создана");
    setTitle("");
    setSlug("");
    setBody("");
  }

  return (
    <div className="page">
      <p>
        <Link to="/admin" className="muted">
          ← Обзор админки
        </Link>
        {" · "}
        <Link to="/blog" className="muted">
          Блог (с + и ×)
        </Link>
      </p>
      <h1>Редактирование блога</h1>
      <form onSubmit={handleSubmit} className="form card">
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
          <textarea value={body} onChange={(e) => setBody(e.target.value)} rows={8} required />
        </label>
        {message && <p className="success">{message}</p>}
        <button type="submit" className="btn btn-primary">
          Создать
        </button>
      </form>
    </div>
  );
}
