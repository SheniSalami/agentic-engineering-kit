import * as React from "react";

/** A title line: a heading, an optional line of text under it, and actions at the end.
 * On a phone the actions drop under the title.
 * Keyboard and screen reader: the browser's own heading (h1, h2 or h3 by size). After a
 * page change, move focus to the page's heading row title (it takes focus from code,
 * not from Tab) so screen readers read where the person is.
 * Error: `error` shows a message under the title (role alert).
 * Disabled: `disabled` greys the row out, for a section that is off. */
export type HeadingRowProps = {
  title: string;
  description?: string;
  size?: "lg" | "md" | "sm";
  actions?: React.ReactNode;
  error?: string;
  disabled?: boolean;
  titleRef?: React.Ref<HTMLHeadingElement>;
};

export function HeadingRow({ title, description, size = "md", actions, error, disabled, titleRef }: HeadingRowProps) {
  const Tag = size === "lg" ? "h1" : size === "md" ? "h2" : "h3";
  return (
    <div className="part-heading-row" data-size={size} data-error={error ? "" : undefined} data-disabled={disabled ? "" : undefined}>
      <div className="part-heading-row__text">
        <Tag className="part-heading-row__title" tabIndex={-1} ref={titleRef}>{title}</Tag>
        {description ? <p className="part-heading-row__description">{description}</p> : null}
        {error ? <p className="part-heading-row__error" role="alert">{error}</p> : null}
      </div>
      {actions ? <div className="part-heading-row__actions">{actions}</div> : null}
    </div>
  );
}
