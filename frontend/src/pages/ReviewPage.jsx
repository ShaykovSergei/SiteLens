import { useState } from "react";
import Header from "../components/Header.jsx";
import Layout from "../components/Layout.jsx";
import ReportView from "../components/ReportView.jsx";
import ReviewForm from "../components/ReviewForm.jsx";
import StatusPanel from "../components/StatusPanel.jsx";
import { useReviewRequest } from "../hooks/useReviewRequest";

export default function ReviewPage() {
  const [url, setUrl] = useState("https://example.com");
  const { status, data, error, isLoading, isSuccess, submit } =
    useReviewRequest();

  async function handleSubmit(event) {
    event.preventDefault();
    if (!url.trim() || isLoading) return;
    await submit(url.trim());
  }

  return (
    <Layout>
      <Header />
      <div className="space-y-4 sm:space-y-5">
        <ReviewForm
          url={url}
          loading={isLoading}
          onUrlChange={setUrl}
          onSubmit={handleSubmit}
        />
        <StatusPanel status={status} error={error} />
        {isSuccess && <ReportView report={data} url={url.trim()} />}
      </div>
    </Layout>
  );
}
