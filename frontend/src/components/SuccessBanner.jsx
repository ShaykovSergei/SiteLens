import { motion } from "framer-motion";

export default function SuccessBanner() {
  return (
    <motion.div
      initial={{ opacity: 0, y: 8 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0 }}
      className="rounded-2xl border border-emerald-200 bg-emerald-50 px-4 py-3 text-sm text-emerald-900 sm:px-5"
      role="status"
    >
      <p className="font-semibold">Отчёт готов</p>
      <p className="mt-0.5 text-emerald-800/80">
        Плюсы, минусы и 5 рекомендаций сформированы
      </p>
    </motion.div>
  );
}
