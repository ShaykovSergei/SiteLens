import { motion } from "framer-motion";

const fadeUp = {
  initial: { opacity: 0, y: 14 },
  animate: { opacity: 1, y: 0 },
  transition: { duration: 0.4, ease: [0.22, 1, 0.36, 1] },
};

export default function Header() {
  return (
    <motion.header
      {...fadeUp}
      className="no-print mb-6 text-center sm:mb-8 sm:text-left"
    >
      <p className="mb-2 text-[11px] font-semibold uppercase tracking-[0.2em] text-accent sm:text-xs">
        SiteLens
      </p>
      <h1 className="text-[1.75rem] font-semibold leading-tight tracking-tight text-ink-900 sm:text-4xl">
        SiteLens
      </h1>
      <p className="mx-auto mt-3 max-w-xl text-sm leading-relaxed text-ink-500 sm:mx-0 sm:text-base">
        Вставьте ссылку на страницу — агент загрузит HTML, извлечёт текст и
        подготовит UX-отчёт: плюсы, минусы и 5 рекомендаций по улучшению.
      </p>
    </motion.header>
  );
}
