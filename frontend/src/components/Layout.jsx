export default function Layout({ children }) {
  return (
    <div className="min-h-screen px-4 py-8 sm:px-6 sm:py-12">
      <div className="mx-auto w-full max-w-content">{children}</div>
    </div>
  );
}
