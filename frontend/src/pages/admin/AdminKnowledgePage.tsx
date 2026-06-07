import { FormEvent, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../../api/client";

export function AdminKnowledgePage() {
  const [title, setTitle] = useState("");
  const [url, setUrl] = useState("");
  const [category, setCategory] = useState("Прочее");
  const [message, setMessage] = useState("");

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    await api.adminCreateLaw({ title, url, category });
    setMessage("Закон добавлен в базу знаний");
    setTitle("");
    setUrl("");
  }

  return (
    <div className="page">
      <p>
        <Link to="/admin" className="muted">
          ← Обзор админки
        </Link>
        {" · "}
        <Link to="/knowledge" className="muted">
          База знаний (с + и ×)
        </Link>
      </p>
      <h1>База знаний — добавление закона</h1>
      <p className="muted">
        Новые записи отображаются вместе со статическим каталогом ФЗ-38 и смежных актов.
      </p>
      <form onSubmit={handleSubmit} className="form card">
        <label>
          Название / статья
          <input value={title} onChange={(e) => setTitle(e.target.value)} required />
        </label>
        <label>
          Ссылка (ConsultantPlus и т.д.)
          <input value={url} onChange={(e) => setUrl(e.target.value)} />
        </label>
        <label>
          Категория
          <input value={category} onChange={(e) => setCategory(e.target.value)} />
        </label>
        {message && <p className="success">{message}</p>}
        <button type="submit" className="btn btn-primary">
          Добавить закон
        </button>
      </form>
    </div>
  );
}
