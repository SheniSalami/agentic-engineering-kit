import * as React from "react";
import * as W from "@radix-ui/react-switch";

/** An on and off switch with its label. Use it for a setting that takes effect at once.
 * Keyboard and screen reader: Radix Switch (role switch; Space or Enter toggles; reads
 * on or off). The label is tied to the switch.
 * Error: `error` sets aria-invalid and reads the message through aria-describedby.
 * Disabled: `disabled`. */
export type SwitchProps = W.SwitchProps & { label: string; error?: string };

export function Switch({ label, error, id, disabled, ...props }: SwitchProps) {
  const auto = React.useId();
  const switchId = id ?? auto;
  const errorId = error ? switchId + "-error" : undefined;
  return (
    <div className="part-switch" data-error={error ? "" : undefined} data-disabled={disabled ? "" : undefined}>
      <div className="part-switch__row">
        <W.Root id={switchId} className="part-switch__track" disabled={disabled}
          aria-invalid={error ? true : undefined} aria-describedby={errorId} {...props}>
          <W.Thumb className="part-switch__thumb" />
        </W.Root>
        <label className="part-switch__label" htmlFor={switchId}>{label}</label>
      </div>
      {error ? <p className="part-switch__error" id={errorId}>{error}</p> : null}
    </div>
  );
}
