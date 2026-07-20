import { getLifecycleStyle } from "../../lib/constants.js";

function LifecyclePill({ status }) {
  const style = getLifecycleStyle(status);
  return (
    <span className={`inline-flex items-center rounded-full px-2 py-0.5 text-[11px] font-medium ${style.bg} ${style.text}`}>
      {status}
    </span>
  );
}

export default LifecyclePill;
