import { FormEvent, useCallback, useEffect, useMemo, useState } from "react";
import { api } from "../api/client";
import { useAuth } from "../auth/AuthContext";
import { LawCard } from "../components/LawCard";
import type { LawItem, PracticeItem } from "../types";

type Tab = "laws" | "practice";

export function KnowledgePage() {
  const { isAdmin, hasPermission } = useAuth();
  const canManage = isAdmin || hasPermission("content:manage");
  const [tab, setTab] = useState<Tab>("laws");
  const [laws, setLaws] = useState<LawItem[]>([]);
  const [practice, setPractice] = useState<PracticeItem[]>([]);
  const [history, setHistory] = useState<string[]>([]);
  const [query, setQuery] = useState("");
  const [category, setCategory] = useState("all");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [showForm, setShowForm] = useState(false);
  const [formTitle, setFormTitle] = useState("");
  const [formUrl, setFormUrl] = useState("");
  const [formCategory, setFormCategory] = useState("Прочее");
  const [formSummary, setFormSummary] = useState("");
  const [message, setMessage] = useState("");

  const loadLaws = useCallback(async (q?: string, cat?: string) => {
    setLoading(true);
    try {
      const data = await api.listLaws(
        q || undefined,
        cat && cat !== "all" ? cat : undefined,
      );
      setLaws(data.categories.flatMap((item) => item.laws));
      setError("");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Ошибка загрузки");
    } finally {
      setLoading(false);
    }
  }, []);

  const loadPractice = useCallback(async (q?: string) => {
    setLoading(true);
    try {
      const data = await api.listPractice(q);
      setPractice(data.items);
      setError("");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Ошибка");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    if (tab === "laws") loadLaws();
    else loadPractice();
  }, [tab, loadLaws, loadPractice]);

  useEffect(() => {
    api.knowledgeSearchHistory().then(setHistory).catch(() => {});
  }, []);

  const categories = useMemo(() => {
    return ["all", ...new Set(laws.map((law) => law.category))];
  }, [laws]);

  const filteredLaws = useMemo(() => {
    const q = query.trim().toLowerCase();
    return laws.filter((law) => {
      const matchesCategory = category === "all" || law.category === category;
      const matchesQuery =
        !q ||
        law.title.toLowerCase().includes(q) ||
        law.category.toLowerCase().includes(q);
      return matchesCategory && matchesQuery;
    });
  }, [laws, query, category]);

  function handleSearch(e: FormEvent) {
    e.preventDefault();
    if (tab === "laws") loadLaws(query, category);
    else loadPractice(query);
  }

  async function handleCreate(e: FormEvent) {
    e.preventDefault();
    if (tab === "laws") {
      await api.adminCreateLaw({
        title: formTitle,
        url: formUrl,
        category: formCategory,
      });
      setMessage("Закон добавлен");
      await loadLaws(query, category);
    } else {
      await api.adminCreatePractice({
        title: formTitle,
        category: formCategory,
        summary: formSummary,
        url: formUrl || undefined,
      });
      setMessage("Материал практики добавлен");
      await loadPractice(query);
    }
    setFormTitle("");
    setFormUrl("");
    setFormSummary("");
    setShowForm(false);
  }

  async function deleteLaw(law: LawItem) {
    if (!confirm(`Удалить «${law.title}»?`)) return;
    await api.adminDeleteLaw(law.id);
    await loadLaws(query, category);
  }

  async function deletePracticeItem(item: PracticeItem) {
    if (!confirm(`Удалить «${item.title}»?`)) return;
    await api.adminDeletePractice(item.id);
    await loadPractice(query);
  }

  return (
    <div className="page knowledge-page">
      <div className="page-toolbar">
        <h1>База знаний</h1>
        {canManage && (
          <button
            type="button"
            className="icon-btn"
            title={tab === "laws" ? "Добавить закон" : "Добавить практику"}
            onClick={() => setShowForm((v) => !v)}
          >
            +
          </button>
        )}
      </div>

      {canManage && showForm && (
        <form onSubmit={handleCreate} className="form card admin-inline-form">
          <label>
            Название
            <input
              value={formTitle}
              onChange={(e) => setFormTitle(e.target.value)}
              required
            />
          </label>
          {tab === "laws" ? (
            <>
              <label>
                Ссылка
                <input value={formUrl} onChange={(e) => setFormUrl(e.target.value)} />
              </label>
              <label>
                Категория
                <input
                  value={formCategory}
                  onChange={(e) => setFormCategory(e.target.value)}
                />
              </label>
            </>
          ) : (
            <>
              <label>
                Категория
                <input
                  value={formCategory}
                  onChange={(e) => setFormCategory(e.target.value)}
                  required
                />
              </label>
              <label>
                Краткое описание
                <textarea
                  value={formSummary}
                  onChange={(e) => setFormSummary(e.target.value)}
                  rows={4}
                  required
                />
              </label>
              <label>
                Ссылка
                <input value={formUrl} onChange={(e) => setFormUrl(e.target.value)} />
              </label>
            </>
          )}
          <button type="submit" className="btn btn-primary">
            Сохранить
          </button>
        </form>
      )}
      {message && <p className="success">{message}</p>}

      <div className="tabs">
        <button
          type="button"
          className={tab === "laws" ? "tab active" : "tab"}
          onClick={() => setTab("laws")}
        >
          Законы
        </button>
        <button
          type="button"
          className={tab === "practice" ? "tab active" : "tab"}
          onClick={() => setTab("practice")}
        >
          Практика
        </button>
      </div>

      <form onSubmit={handleSearch} className="knowledge-toolbar card">
        <label>
          Поиск
          <input
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Запрос…"
          />
        </label>
        {tab === "laws" && (
          <label>
            Категория
            <select value={category} onChange={(e) => setCategory(e.target.value)}>
              {categories.map((item) => (
                <option key={item} value={item}>
                  {item === "all" ? "Все" : item}
                </option>
              ))}
            </select>
          </label>
        )}
        <button type="submit" className="btn btn-primary">
          Найти
        </button>
      </form>

      {history.length > 0 && (
        <p className="muted">История поиска: {history.slice(0, 5).join(" · ")}</p>
      )}

      {loading ? (
        <p className="muted">Загрузка…</p>
      ) : error ? (
        <p className="error">{error}</p>
      ) : tab === "laws" ? (
        <div className="grid laws-grid">
          {filteredLaws.map((law) => (
            <div key={law.id} className="law-card-wrap">
              {canManage && law.is_custom && (
                <button
                  type="button"
                  className="icon-btn icon-btn-danger card-delete"
                  title="Удалить"
                  onClick={() => deleteLaw(law)}
                >
                  ×
                </button>
              )}
              <LawCard law={law} />
            </div>
          ))}
        </div>
      ) : (
        <div className="card-list">
          {practice.map((p) => (
            <article key={p.id} className="card card-with-actions">
              {canManage && (
                <button
                  type="button"
                  className="icon-btn icon-btn-danger card-delete"
                  title="Удалить"
                  onClick={() => deletePracticeItem(p)}
                >
                  ×
                </button>
              )}
              <h3>{p.title}</h3>
              <p className="muted">{p.category}</p>
              <p>{p.summary}</p>
            </article>
          ))}
        </div>
      )}
    </div>
  );
}
