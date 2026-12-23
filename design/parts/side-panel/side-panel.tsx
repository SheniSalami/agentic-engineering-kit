import * as React from "react";
import * as D from "@radix-ui/react-dialog";

/** A panel that slides in from the side over the page, for detail or a short form.
 * Keyboard and screen reader: Radix Dialog (role dialog, modal; focus moves into the
 * panel and stays there; Escape or the close button closes it and puts focus back on
 * what opened it; the title and description name it).
 * Error: `error` shows a message at the top of the panel (role alert).
 * Disabled: `disabled` greys the body out while something is saving. */
export type SidePanelProps = {
  open?: boolean;
  onOpenChange?: (open: boolean) => void;
  trigger?: React.ReactNode;
  title: string;
  description?: string;
  side?: "end" | "start";
  size?: "md" | "lg";
  error?: string;
  disabled?: boolean;
  footer?: React.ReactNode;
  children?: React.ReactNode;
};

export function SidePanel({ open, onOpenChange, trigger, title, description, side = "end", size = "md", error, disabled, footer, children }: SidePanelProps) {
  return (
    <D.Root open={open} onOpenChange={onOpenChange}>
      {trigger ? <D.Trigger asChild>{trigger}</D.Trigger> : null}
      <D.Portal>
        <D.Overlay className="part-side-panel__scrim" />
        <D.Content className="part-side-panel" data-side={side} data-size={size}
          data-error={error ? "" : undefined} data-disabled={disabled ? "" : undefined} aria-busy={disabled || undefined}>
          <div className="part-side-panel__head">
            <D.Title className="part-side-panel__title">{title}</D.Title>
            <D.Close className="part-side-panel__close" aria-label="Close">
              <svg width="14" height="14" viewBox="0 0 14 14" fill="none" aria-hidden><path d="M2 2l10 10M12 2L2 12" stroke="currentColor" strokeWidth="1.8" /></svg>
            </D.Close>
          </div>
          {description ? <D.Description className="part-side-panel__description">{description}</D.Description> : null}
          {error ? <p className="part-side-panel__error" role="alert">{error}</p> : null}
          <div className="part-side-panel__body">{children}</div>
          {footer ? <div className="part-side-panel__footer">{footer}</div> : null}
        </D.Content>
      </D.Portal>
    </D.Root>
  );
}
