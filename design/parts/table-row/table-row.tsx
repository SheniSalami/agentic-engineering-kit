import * as React from "react";

/** A table and its rows. The table scrolls inside its own box on a narrow screen, so the
 * page never scrolls sideways.
 * Keyboard and screen reader: the browser's own table (a caption names it; header cells
 * name their columns). A row with `onPress` is reached by Tab and pressed by Enter or
 * Space; `selected` sets aria-selected.
 * Error: `error` on a row marks it (an edge in the error colour) and its words must say
 * what is wrong, for example in a cell.
 * Disabled: `disabled` greys a row out and stops presses. */
export function Table({ caption, children, className }: { caption: string; children: React.ReactNode; className?: string }) {
  return (
    <div className={["part-table", className].filter(Boolean).join(" ")} tabIndex={0} role="region" aria-label={caption}>
      <table className="part-table__table">
        <caption className="part-table__caption">{caption}</caption>
        {children}
      </table>
    </div>
  );
}

export function TableHead({ columns }: { columns: string[] }) {
  return (
    <thead>
      <tr className="part-table-row" data-head="">
        {columns.map((c) => <th key={c} scope="col" className="part-table-row__head">{c}</th>)}
      </tr>
    </thead>
  );
}

export type TableRowProps = React.HTMLAttributes<HTMLTableRowElement> & {
  density?: "md" | "sm";
  selected?: boolean;
  error?: boolean;
  disabled?: boolean;
  onPress?: () => void;
};

export function TableRow({ density = "md", selected, error, disabled, onPress, className, ...props }: TableRowProps) {
  const pressable = Boolean(onPress) && !disabled;
  return (
    <tr
      className={["part-table-row", className].filter(Boolean).join(" ")}
      data-density={density}
      aria-selected={selected || undefined}
      data-error={error ? "" : undefined}
      data-disabled={disabled ? "" : undefined}
      aria-disabled={disabled || undefined}
      tabIndex={pressable ? 0 : undefined}
      onClick={pressable ? onPress : undefined}
      onKeyDown={pressable ? (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); onPress!(); } } : undefined}
      data-pressable={pressable ? "" : undefined}
      {...props}
    />
  );
}

export function TableCell({ muted, children, ...props }: React.TdHTMLAttributes<HTMLTableCellElement> & { muted?: boolean }) {
  return <td className="part-table-row__cell" data-muted={muted ? "" : undefined} {...props}>{children}</td>;
}
