import * as React from "react";
import * as T from "@radix-ui/react-tooltip";

/** A short hint that shows when a control is hovered or focused. Never put anything
 * the person needs only in a tooltip: phones have no hover.
 * Keyboard and screen reader: Radix Tooltip (shows on focus and hover; Escape hides it;
 * the hint is tied to the control with aria-describedby). Wrap the app once in
 * TooltipProvider.
 * Error: `error` shows the hint in the error colours.
 * Disabled: a disabled control gets no hover or focus, so put the tooltip on a wrapper
 * with `disabled` set, and the hint reads as off. */
export const TooltipProvider = T.Provider;

export type TooltipProps = {
  text: string;
  side?: "top" | "bottom";
  error?: boolean;
  disabled?: boolean;
  open?: boolean;
  defaultOpen?: boolean;
  children: React.ReactElement;
};

export function Tooltip({ text, side = "top", error, disabled, open, defaultOpen, children }: TooltipProps) {
  return (
    <T.Root delayDuration={300} open={open} defaultOpen={defaultOpen}>
      <T.Trigger asChild>{children}</T.Trigger>
      <T.Portal>
        <T.Content side={side} sideOffset={6} className="part-tooltip"
          data-error={error ? "" : undefined} data-disabled={disabled ? "" : undefined}>
          {text}
        </T.Content>
      </T.Portal>
    </T.Root>
  );
}
