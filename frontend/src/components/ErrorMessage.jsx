import { motion } from "framer-motion";

export default function ErrorMessage({ message }) {
  if (!message) return null;

  return (
    <motion.div
      initial={{ opacity: 0, y: 8 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0 }}
      className="rounded-2xl border border-red-200 bg-red-50 px-4 py-4 text-sm text-red-800 sm:px-5"
      role="alert"
    >
      <p className="font-semibold">Ошибка</p>
      <p className="mt-1 leading-relaxed">{message}</p>
    </motion.div>
  );
}
