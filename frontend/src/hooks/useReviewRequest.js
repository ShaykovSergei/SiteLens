import { useCallback, useState } from "react";
import { getErrorMessage, reviewUrl } from "../api/client";
import { RequestStatus } from "../constants/status";

const initialState = {
  status: RequestStatus.IDLE,
  data: null,
  error: "",
};

export function useReviewRequest() {
  const [state, setState] = useState(initialState);

  const reset = useCallback(() => {
    setState(initialState);
  }, []);

  const submit = useCallback(async (url) => {
    setState({
      status: RequestStatus.LOADING,
      data: null,
      error: "",
    });

    try {
      const data = await reviewUrl(url);
      setState({
        status: RequestStatus.SUCCESS,
        data,
        error: "",
      });
      return data;
    } catch (err) {
      setState({
        status: RequestStatus.ERROR,
        data: null,
        error: getErrorMessage(err),
      });
      return null;
    }
  }, []);

  return {
    status: state.status,
    data: state.data,
    error: state.error,
    isLoading: state.status === RequestStatus.LOADING,
    isSuccess: state.status === RequestStatus.SUCCESS,
    isError: state.status === RequestStatus.ERROR,
    submit,
    reset,
  };
}
