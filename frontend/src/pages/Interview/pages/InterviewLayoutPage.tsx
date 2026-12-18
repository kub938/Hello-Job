import { useEffect } from "react";
import { Outlet, useLocation } from "react-router";

function InterviewLayoutPage() {
  const { pathname } = useLocation();

  useEffect(() => {
    window.scrollTo(0, 0);
  }, [pathname]);

  return (
    <div className="w-full h-full my-5">
      <Outlet />
    </div>
  );
}

export default InterviewLayoutPage;
