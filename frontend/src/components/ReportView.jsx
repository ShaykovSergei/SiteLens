import { useRef, useState } from "react";
import { motion } from "framer-motion";
import html2canvas from "html2canvas";
import { jsPDF } from "jspdf";

const SECTIONS = [
  {
    key: "pros",
    title: "Плюсы",
    accent: "border-emerald-200 bg-emerald-50/60",
    badge: "text-emerald-800 bg-emerald-100",
  },
  {
    key: "cons",
    title: "Минусы",
    accent: "border-amber-200 bg-amber-50/60",
    badge: "text-amber-900 bg-amber-100",
  },
  {
    key: "recommendations",
    title: "Рекомендации",
    accent: "border-accent/25 bg-accent-soft/50",
    badge: "text-accent-dark bg-accent-soft",
  },
];

function buildFilename(url) {
  try {
    const host = url ? new URL(url).hostname.replace(/\./g, "-") : "report";
    return `sitelens-ux-${host}.pdf`;
  } catch {
    return "sitelens-ux-report.pdf";
  }
}

export default function ReportView({ report, url }) {
  const reportRef = useRef(null);
  const [saving, setSaving] = useState(false);

  if (!report) return null;

  async function handleDownloadPdf() {
    if (!reportRef.current || saving) return;

    setSaving(true);
    try {
      const canvas = await html2canvas(reportRef.current, {
        scale: 2,
        useCORS: true,
        backgroundColor: "#ffffff",
        logging: false,
      });

      const imgData = canvas.toDataURL("image/png");
      const pdf = new jsPDF({
        orientation: "portrait",
        unit: "mm",
        format: "a4",
      });

      const pageWidth = pdf.internal.pageSize.getWidth();
      const pageHeight = pdf.internal.pageSize.getHeight();
      const margin = 10;
      const contentWidth = pageWidth - margin * 2;
      const contentHeight = (canvas.height * contentWidth) / canvas.width;

      let heightLeft = contentHeight;
      let position = margin;

      pdf.addImage(imgData, "PNG", margin, position, contentWidth, contentHeight);
      heightLeft -= pageHeight - margin * 2;

      while (heightLeft > 0) {
        position = margin - (contentHeight - heightLeft);
        pdf.addPage();
        pdf.addImage(
          imgData,
          "PNG",
          margin,
          position,
          contentWidth,
          contentHeight
        );
        heightLeft -= pageHeight - margin * 2;
      }

      pdf.save(buildFilename(url));
    } catch (err) {
      console.error(err);
      window.alert("Не удалось сформировать PDF. Попробуйте ещё раз.");
    } finally {
      setSaving(false);
    }
  }

  return (
    <motion.section
      initial={{ opacity: 0, y: 16 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4, ease: [0.22, 1, 0.36, 1] }}
      className="space-y-4"
    >
      <div className="no-print flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h2 className="text-xs font-semibold uppercase tracking-wide text-ink-500 sm:text-sm">
            UX-отчёт
          </h2>
          {url && (
            <p className="mt-1 break-all text-sm text-ink-500">{url}</p>
          )}
        </div>
        <button
          type="button"
          onClick={handleDownloadPdf}
          className="btn-secondary w-full sm:w-auto"
          disabled={saving}
        >
          {saving ? "Формируем PDF…" : "Скачать PDF"}
        </button>
      </div>

      <div
        ref={reportRef}
        className="report-print space-y-4 rounded-2xl bg-white p-4 sm:p-5"
      >
        <div className="mb-2 border-b border-ink-200 pb-3">
          <p className="text-lg font-semibold text-ink-900">
            SiteLens — UX-отчёт
          </p>
          {url && <p className="mt-1 break-all text-sm text-ink-700">{url}</p>}
          <p className="mt-1 text-xs text-ink-500">
            {new Date().toLocaleString("ru-RU")}
          </p>
        </div>

        {SECTIONS.map((section, sectionIndex) => {
          const items = report[section.key] || [];
          return (
            <motion.div
              key={section.key}
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.08 * sectionIndex }}
              className={`report-section rounded-2xl border p-4 shadow-sm sm:p-5 ${section.accent}`}
            >
              <div className="mb-3 flex items-center justify-between gap-3">
                <h3 className="text-sm font-semibold text-ink-900 sm:text-base">
                  {section.title}
                </h3>
                <span
                  className={`rounded-lg px-2 py-0.5 text-xs font-semibold ${section.badge}`}
                >
                  {items.length}
                </span>
              </div>
              <ul className="space-y-2.5">
                {items.map((item, index) => (
                  <li
                    key={`${section.key}-${index}`}
                    className="rounded-xl border border-white/70 bg-white/90 px-3.5 py-3 text-sm leading-relaxed text-ink-700 shadow-sm"
                  >
                    <span className="mr-2 font-semibold text-ink-400">
                      {index + 1}.
                    </span>
                    {item}
                  </li>
                ))}
              </ul>
            </motion.div>
          );
        })}
      </div>
    </motion.section>
  );
}
