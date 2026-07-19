import { motion } from "framer-motion";

export default function Loader() {
  return (
    <motion.div
      initial={{ opacity: 0, y: 8 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: -6 }}
      className="flex items-center gap-3 rounded-2xl border border-ink-200 bg-white px-4 py-4 shadow-card sm:px-5"
      role="status"
      aria-live="polite"
    >
      <span className="relative flex h-5 w-5 shrink-0">
        <span className="absolute inline-flex h-full w-full animate-ping rounded-full bg-accent/25" />
        <span className="relative inline-flex h-5 w-5 animate-spin rounded-full border-2 border-accent/20 border-t-accent" />
      </span>
      <div>
        <p className="text-sm font-medium text-ink-900">Анализируем страницу…</p>
        <p className="text-xs text-ink-500">
          Загрузка HTML, извлечение текста и запрос к модели
        </p>
      </div>
    </motion.div>
  );
}
