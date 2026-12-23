import * as React from "react";
import * as Menu from "@radix-ui/react-dropdown-menu";

/** A menu of actions that opens from a trigger.
 * Keyboard and screen reader: Radix DropdownMenu (Enter, Space or Arrow Down opens it;
 * arrows move; Enter picks; Escape closes and puts focus back on the trigger; typing a
 * letter jumps to the item). The trigger is your own button (asChild).
 * Error: `error` on an item marks a harmful action (shown in the error colour, and its
 * words must say so). `error` on the trigger marks a choice that is wrong.
 * Disabled: `disabled` on an item or on the trigger. */
export const Dropdown = Menu.Root;

export const DropdownTrigger = React.forwardRef<HTMLButtonElement, Menu.DropdownMenuTriggerProps & { error?: boolean }>(
  function DropdownTrigger({ error, className, ...props }, ref) {
    return <Menu.Trigger ref={ref} className={["part-dropdown__trigger", className].filter(Boolean).join(" ")}
      data-error={error ? "" : undefined} {...props} />;
  },
);

export function DropdownContent({ align = "start", className, children, ...props }: Menu.DropdownMenuContentProps) {
  return (
    <Menu.Portal>
      <Menu.Content align={align} sideOffset={6} className={["part-dropdown", className].filter(Boolean).join(" ")} {...props}>
        {children}
      </Menu.Content>
    </Menu.Portal>
  );
}

export const DropdownItem = React.forwardRef<HTMLDivElement, Menu.DropdownMenuItemProps & { error?: boolean }>(
  function DropdownItem({ error, className, ...props }, ref) {
    return <Menu.Item ref={ref} className={["part-dropdown__item", className].filter(Boolean).join(" ")}
      data-error={error ? "" : undefined} {...props} />;
  },
);

export function DropdownLabel(props: Menu.DropdownMenuLabelProps) {
  return <Menu.Label className="part-dropdown__label" {...props} />;
}

export function DropdownSeparator() {
  return <Menu.Separator className="part-dropdown__separator" />;
}
