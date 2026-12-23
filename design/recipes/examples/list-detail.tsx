import * as React from "react";
import { Badge, Button, HeadingRow, SidePanel, Table, TableCell, TableHead, TableRow } from "../../parts";

const PEOPLE = [
  { id: "1", name: "Ana Lima", team: "Design", state: "Active" },
  { id: "2", name: "Joe Park", team: "Support", state: "Invited" },
  { id: "3", name: "Mia Chen", team: "Sales", state: "Active" },
];

export function ListDetailExample() {
  const [openId, setOpenId] = React.useState<string | null>(null);
  const person = PEOPLE.find((p) => p.id === openId);
  return (
    <div className="recipe">
      <HeadingRow title="Team" size="md" actions={<Button size="sm">Invite</Button>} />
      <Table caption="People">
        <TableHead columns={["Name", "Team", "State"]} />
        <tbody>
          {PEOPLE.map((p) => (
            <TableRow key={p.id} onPress={() => setOpenId(p.id)} selected={p.id === openId} aria-label={"Open " + p.name}>
              <TableCell>{p.name}</TableCell>
              <TableCell muted>{p.team}</TableCell>
              <TableCell><Badge variant={p.state === "Active" ? "success" : "neutral"}>{p.state}</Badge></TableCell>
            </TableRow>
          ))}
        </tbody>
      </Table>
      <SidePanel open={Boolean(person)} onOpenChange={(o) => { if (!o) setOpenId(null); }}
        title={person ? person.name : ""} description="Details and actions for this person."
        footer={<><Button variant="secondary" onClick={() => setOpenId(null)}>Close</Button><Button>Save</Button></>}>
        {person ? (
          <dl className="recipe-fields">
            <dt>Team</dt><dd>{person.team}</dd>
            <dt>State</dt><dd>{person.state}</dd>
          </dl>
        ) : null}
      </SidePanel>
    </div>
  );
}
