import { useSystemState } from "../useSystemState";

export function StepperPanel() {
  const systemState = useSystemState();
  const stepper = systemState.stepper;

  const stepperValue = stepper.data?.value ?? 0;

  return (
    <div className="border border-red-600 rounded-xl p-3 font-mono">
      <p className="text-gray-500 text-xs uppercase tracking-widest">
        Stepper
      </p>
      <p className="text-gray-300">
        {stepperValue}
      </p>
    </div>
  );
}