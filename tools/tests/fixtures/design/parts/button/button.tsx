import * as React from "react";
import { Slot } from "@radix-ui/react-slot";

/** One button with a style option and a size option.
 * Keyboard and screen reader: the browser's own button (Enter and Space press it).
 * asChild: renders your link or other element instead, with the same look (Radix Slot).
 * Error: set `error` and point `aria-describedby` at the message that says what is wrong.
 * Disabled: the browser's `disabled`; for a link, `aria-disabled`. */
export type ButtonProps = React.ButtonHTMLAttributes<HTMLButtonElement> & {
  variant?: "primary" | "secondary" | "ghost" | "danger";
  size?: "sm" | "md" | "lg" | "icon";
  asChild?: boolean;
  error?: boolean;
};

export const Button = React.forwardRef<HTMLButtonElement, ButtonProps>(function Button(
  { variant = "primary", size = "md", asChild = false, error = false, className, type, ...props },
  ref,
) {
  const Comp: React.ElementType = asChild ? Slot : "button";
  return (
    <Comp
      ref={ref}
      type={asChild ? undefined : type ?? "button"}
      className={["part-button", className].filter(Boolean).join(" ")}
      data-variant={variant}
      data-size={size}
      data-error={error ? "" : undefined}
      {...props}
    />
  );
});
