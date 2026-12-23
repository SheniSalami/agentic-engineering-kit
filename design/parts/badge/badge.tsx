import * as React from "react";

/** A short word in a pill: a status, a count, a tag. Never colour alone: the word says it.
 * Keyboard and screen reader: plain text; it is read as part of its line. With
 * `onClick` it becomes the browser's own button (Tab reaches it, Enter presses it).
 * Error: the "error" style.
 * Disabled: `disabled` greys it out. */
export type BadgeProps = React.HTMLAttributes<HTMLElement> & {
  variant?: "neutral" | "accent" | "success" | "warning" | "error";
  disabled?: boolean;
};

export function Badge({ variant = "neutral", disabled, onClick, className, ...props }: BadgeProps) {
  const shared = {
    className: ["part-badge", className].filter(Boolean).join(" "),
    "data-variant": variant,
    "data-error": variant === "error" ? "" : undefined,
    "data-disabled": disabled ? "" : undefined,
  };
  if (onClick) {
    return <button type="button" onClick={onClick as React.MouseEventHandler<HTMLButtonElement>} disabled={disabled} {...shared} {...(props as React.ButtonHTMLAttributes<HTMLButtonElement>)} />;
  }
  return <span {...shared} {...props} />;
}
