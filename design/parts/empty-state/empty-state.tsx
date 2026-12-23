import * as React from "react";

/** What a list, table or area shows when it has nothing in it: a title, one line, and
 * the one action that fills it.
 * Keyboard and screen reader: a plain section with a heading; its action is a part
 * (for example a button). `error` makes it the "could not load" state (role alert).
 * Disabled: `disabled` greys it out when the person can not add anything here. */
export type EmptyStateProps = {
  title: string;
  text?: string;
  action?: React.ReactNode;
  icon?: React.ReactNode;
  size?: "md" | "lg";
  error?: boolean;
  disabled?: boolean;
};

export function EmptyState({ title, text, action, icon, size = "md", error, disabled }: EmptyStateProps) {
  return (
    <section className="part-empty-state" data-size={size} data-error={error ? "" : undefined}
      data-disabled={disabled ? "" : undefined} role={error ? "alert" : undefined} tabIndex={-1}>
      {icon ? <div className="part-empty-state__icon" aria-hidden>{icon}</div> : null}
      <h3 className="part-empty-state__title">{title}</h3>
      {text ? <p className="part-empty-state__text">{text}</p> : null}
      {action ? <div className="part-empty-state__action">{action}</div> : null}
    </section>
  );
}
