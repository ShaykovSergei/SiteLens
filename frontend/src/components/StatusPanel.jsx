import { AnimatePresence } from "framer-motion";
import { RequestStatus } from "../constants/status";
import ErrorMessage from "./ErrorMessage.jsx";
import Loader from "./Loader.jsx";
import SuccessBanner from "./SuccessBanner.jsx";

export default function StatusPanel({ status, error }) {
  return (
    <div className="no-print">
      <AnimatePresence mode="wait">
        {status === RequestStatus.LOADING && <Loader key="loading" />}
        {status === RequestStatus.ERROR && (
          <ErrorMessage key="error" message={error} />
        )}
        {status === RequestStatus.SUCCESS && <SuccessBanner key="success" />}
      </AnimatePresence>
    </div>
  );
}
