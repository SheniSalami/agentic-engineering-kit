import * as React from "react";
import { Badge, BigNumber, Button, HeadingRow, Table, TableCell, TableHead, TableRow } from "../../parts";

const ROWS = [
  { name: "North shop", orders: "182", status: "On track" },
  { name: "Harbour shop", orders: "97", status: "Slow" },
  { name: "Online", orders: "1,204", status: "On track" },
];

export function DashboardExample() {
  return (
    <div className="recipe">
      <HeadingRow title="This week" size="md" actions={<Button variant="secondary" size="sm">Last week</Button>} />
      <div className="recipe-numbers">
        <BigNumber label="Orders" value="1,483" change="up 12% on last week" trend="up" />
        <BigNumber label="Returns" value="38" change="down 4 on last week" trend="down" />
        <BigNumber label="Average basket" value="£42" change="same as last week" trend="flat" />
        <BigNumber label="Stock alerts" error="Could not load. Try again in a minute." />
      </div>
      <Table caption="Orders by shop">
        <TableHead columns={["Shop", "Orders", "Status"]} />
        <tbody>
          {ROWS.map((r) => (
            <TableRow key={r.name}>
              <TableCell>{r.name}</TableCell>
              <TableCell>{r.orders}</TableCell>
              <TableCell><Badge variant={r.status === "Slow" ? "warning" : "success"}>{r.status}</Badge></TableCell>
            </TableRow>
          ))}
        </tbody>
      </Table>
      <div><Button variant="ghost" size="sm">See all</Button></div>
    </div>
  );
}
