import * as React from "react";

/** One number that matters, with its label and how it moved.
 * Keyboard and screen reader: plain text in reading order: label, number, change. The
 * change says its direction in words ("up 12% on last week"), never by colour alone.
 * Error: `error` is the "could not load" state (role alert), with no number shown.
 * Disabled: `disabled` greys it out when the number is old or has no data. */
export type BigNumberProps = {
  label: string;
  value?: string;
  change?: string;
  trend?: "up" | "down" | "flat";
  error?: string;
  disabled?: boolean;
};

const ARROW = { up: "\u2191", down: "\u2193", flat: "\u2192" };

export function BigNumber({ label, value, change, trend = "flat", error, disabled }: BigNumberProps) {
  return (
    <div className="part-big-number" data-trend={trend} data-error={error ? "" : undefined} data-disabled={disabled ? "" : undefined} tabIndex={-1}>
      <p className="part-big-number__label">{label}</p>
      {error
        ? <p className="part-big-number__error" role="alert">{error}</p>
        : <p className="part-big-number__value">{value}</p>}
      {change && !error ? <p className="part-big-number__change"><span aria-hidden>{ARROW[trend]} </span>{change}</p> : null}
    </div>
  );
}
