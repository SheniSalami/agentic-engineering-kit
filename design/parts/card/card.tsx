import * as React from "react";

/** A box that groups related things. Give it `onClick` or `href` and it becomes one
 * pressable area.
 * Keyboard and screen reader: a plain section; pressable, it is the browser's own
 * button or link (Tab reaches it, Enter presses it). Give a pressable card a short
 * accessible name.
 * Error: `error` shows the message in the card's top line (role alert).
 * Disabled: `disabled` greys it out and, when pressable, stops presses. */
export type CardProps = React.HTMLAttributes<HTMLElement> & {
  variant?: "plain" | "raised" | "sunken";
  padding?: "md" | "lg";
  href?: string;
  error?: string;
  disabled?: boolean;
};

export function Card({ variant = "plain", padding = "md", href, onClick, error, disabled, className, children, ...props }: CardProps) {
  const shared = {
    className: ["part-card", className].filter(Boolean).join(" "),
    "data-variant": variant,
    "data-padding": padding,
    "data-error": error ? "" : undefined,
    "data-disabled": disabled ? "" : undefined,
    "data-pressable": href || onClick ? "" : undefined,
  };
  const body = (
    <>
      {error ? <p className="part-card__error" role="alert">{error}</p> : null}
      {children}
    </>
  );
  if (href) {
    return <a href={disabled ? undefined : href} aria-disabled={disabled || undefined} {...shared} {...(props as React.AnchorHTMLAttributes<HTMLAnchorElement>)}>{body}</a>;
  }
  if (onClick) {
    return <button type="button" onClick={onClick as React.MouseEventHandler<HTMLButtonElement>} disabled={disabled} {...shared} {...(props as React.ButtonHTMLAttributes<HTMLButtonElement>)}>{body}</button>;
  }
  return <section aria-disabled={disabled || undefined} {...shared} {...props}>{body}</section>;
}
