import * as React from "react";
import * as T from "@radix-ui/react-tabs";

/** A row of tabs, each showing one panel.
 * Keyboard and screen reader: Radix Tabs (role tablist, tab and tabpanel; Left and
 * Right move between tabs; Home and End jump; the tab names its panel).
 * Error: `error` on a tab marks a panel with a problem (a dot and the error colour;
 * add the word to the tab's aria-label, for example "Billing, has an error").
 * Disabled: `disabled` on a tab. */
export type TabsProps = T.TabsProps & { variant?: "line" | "filled" };

export function Tabs({ variant = "line", className, ...props }: TabsProps) {
  return <T.Root className={["part-tabs", className].filter(Boolean).join(" ")} data-variant={variant} {...props} />;
}

export function TabList(props: T.TabsListProps) {
  return <T.List className="part-tabs__list" {...props} />;
}

export const Tab = React.forwardRef<HTMLButtonElement, T.TabsTriggerProps & { error?: boolean }>(
  function Tab({ error, className, ...props }, ref) {
    return <T.Trigger ref={ref} className={["part-tabs__tab", className].filter(Boolean).join(" ")}
      data-error={error ? "" : undefined} {...props} />;
  },
);

export function TabPanel(props: T.TabsContentProps) {
  return <T.Content className="part-tabs__panel" {...props} />;
}
