import { motion } from "framer-motion";

export default function ReviewForm({ url, loading, onUrlChange, onSubmit }) {
  return (
    <motion.form
      initial={{ opacity: 0, y: 16 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4, delay: 0.05 }}
      onSubmit={onSubmit}
      className="no-print space-y-4 rounded-2xl border border-ink-200 bg-white/95 p-4 shadow-card backdrop-blur sm:p-5"
    >
      <div>
        <label
          htmlFor="url"
          className="mb-2 block text-xs font-semibold uppercase tracking-wide text-ink-500"
        >
          URL сайта
        </label>
        <input
          id="url"
          type="url"
          className="field"
          placeholder="https://example.com"
          value={url}
          onChange={(e) => onUrlChange(e.target.value)}
          disabled={loading}
          required
          autoComplete="url"
        />
        <p className="mt-2 text-xs text-ink-500">
          Агент вызовет <code className="text-ink-700">run(url)</code>: HTML →
          текст → UX-промпт → отчёт
        </p>
      </div>

      <div className="flex flex-col-reverse gap-3 sm:flex-row sm:items-center sm:justify-end">
        <button
          type="submit"
          className="btn-primary w-full sm:w-auto sm:min-w-[180px]"
          disabled={loading || !url.trim()}
        >
          {loading ? "Анализируем…" : "Получить UX-отчёт"}
        </button>
      </div>
    </motion.form>
  );
}
