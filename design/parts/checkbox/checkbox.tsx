import * as React from "react";
import * as C from "@radix-ui/react-checkbox";

/** A checkbox with its label.
 * Keyboard and screen reader: Radix Checkbox (role checkbox; Space toggles; reads
 * checked, not checked or mixed). The label is tied to the box.
 * Error: `error` sets aria-invalid and reads the message through aria-describedby.
 * Disabled: `disabled`. */
export type CheckboxProps = C.CheckboxProps & { label: string; error?: string };

export function Checkbox({ label, error, id, disabled, ...props }: CheckboxProps) {
  const auto = React.useId();
  const boxId = id ?? auto;
  const errorId = error ? boxId + "-error" : undefined;
  return (
    <div className="part-checkbox" data-error={error ? "" : undefined} data-disabled={disabled ? "" : undefined}>
      <div className="part-checkbox__row">
        <C.Root id={boxId} className="part-checkbox__box" disabled={disabled}
          aria-invalid={error ? true : undefined} aria-describedby={errorId} {...props}>
          <C.Indicator className="part-checkbox__mark">
            <svg width="12" height="12" viewBox="0 0 12 12" fill="none" aria-hidden><path d="M2 6l3 3 5-6" stroke="currentColor" strokeWidth="2" /></svg>
          </C.Indicator>
        </C.Root>
        <label className="part-checkbox__label" htmlFor={boxId}>{label}</label>
      </div>
      {error ? <p className="part-checkbox__error" id={errorId}>{error}</p> : null}
    </div>
  );
}
