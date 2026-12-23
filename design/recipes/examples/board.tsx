import * as React from "react";
import { Badge, Card, Dropdown, DropdownContent, DropdownItem, DropdownTrigger, EmptyState, HeadingRow } from "../../parts";

type Item = { id: string; title: string; line: string; status: "neutral" | "accent" | "warning" };
const START: Record<string, Item[]> = {
  "To do": [
    { id: "a", title: "Write the welcome email", line: "Due Friday", status: "neutral" },
    { id: "b", title: "Pick the price page photo", line: "Due Monday", status: "accent" },
  ],
  Doing: [{ id: "c", title: "Fix the sign-in link", line: "Started today", status: "warning" }],
  Done: [],
};

export function BoardExample() {
  const [cols, setCols] = React.useState(START);
  const move = (id: string, to: string) =>
    setCols((c) => {
      const all = Object.values(c).flat();
      const item = all.find((i) => i.id === id)!;
      const next: Record<string, Item[]> = {};
      for (const k of Object.keys(c)) next[k] = c[k].filter((i) => i.id !== id);
      next[to] = [...next[to], item];
      return next;
    });
  return (
    <div className="recipe">
      <HeadingRow title="Launch tasks" size="md" description="Three steps; move a card with its menu." />
      <div className="recipe-board" role="list" aria-label="Columns">
        {Object.entries(cols).map(([name, items]) => (
          <Card key={name} variant="sunken" className="recipe-board__column" role="listitem" aria-label={name}>
            <div className="recipe-line"><HeadingRow title={name} size="sm" /><Badge>{items.length}</Badge></div>
            <div className="recipe-board__items">
              {items.length === 0 ? <EmptyState title="Nothing here yet" text="Move a card here when it is done." /> : null}
              {items.map((i) => (
                <Card key={i.id} variant="plain">
                  <p className="recipe-title">{i.title}</p>
                  <p className="recipe-muted">{i.line}</p>
                  <div className="recipe-line">
                    <Badge variant={i.status}>{i.status === "warning" ? "Late" : i.status === "accent" ? "New" : "Open"}</Badge>
                    <Dropdown>
                      <DropdownTrigger aria-label={"Move " + i.title}>Move</DropdownTrigger>
                      <DropdownContent>
                        {Object.keys(cols).filter((k) => k !== name).map((k) => (
                          <DropdownItem key={k} onSelect={() => move(i.id, k)}>Move to {k}</DropdownItem>
                        ))}
                      </DropdownContent>
                    </Dropdown>
                  </div>
                </Card>
              ))}
            </div>
          </Card>
        ))}
      </div>
    </div>
  );
}
