import * as React from "react";
import { createRoot } from "react-dom/client";
import {
  Badge, BigNumber, Button, Card, Checkbox, Dropdown, DropdownContent, DropdownItem, DropdownLabel,
  DropdownSeparator, DropdownTrigger, EmptyState, HeadingRow, Select, SidePanel, Switch, Tab, TabList,
  TabPanel, Table, TableCell, TableHead, TableRow, Tabs, TextField, Tooltip, TooltipProvider,
} from "../parts";
import { BoardExample } from "../recipes/examples/board";
import { DashboardExample } from "../recipes/examples/dashboard";
import { ListDetailExample } from "../recipes/examples/list-detail";
import { FormExample } from "../recipes/examples/form";

function Part({ name, note, children }: { name: string; note: string; children: React.ReactNode }) {
  return (
    <section className="gallery-part" aria-labelledby={"part-" + name}>
      <h2 className="gallery-part__name" id={"part-" + name}>{name}</h2>
      <p className="gallery-note">{note}</p>
      <div className="gallery-part__body">{children}</div>
    </section>
  );
}

function Line({ label, children }: { label: string; children: React.ReactNode }) {
  return (
    <div className="gallery-line">
      <span className="gallery-line__label">{label}</span>
      <div className="gallery-line__items">{children}</div>
    </div>
  );
}

function ThemeSwitch() {
  const set = (t: string | null) => {
    if (t) document.documentElement.setAttribute("data-theme", t);
    else document.documentElement.removeAttribute("data-theme");
  };
  return (
    <div className="gallery-line__items" role="group" aria-label="Colour mode">
      <Button variant="secondary" size="sm" onClick={() => set("light")}>Light</Button>
      <Button variant="secondary" size="sm" onClick={() => set("dark")}>Dark</Button>
      <Button variant="ghost" size="sm" onClick={() => set(null)}>System</Button>
    </div>
  );
}

function Gallery() {
  return (
    <TooltipProvider>
      <main className="gallery">
        <HeadingRow size="lg" title="Design kit gallery"
          description="Every part, with its options and its focus, error and disabled states. Press Tab to see the focus ring."
          actions={<ThemeSwitch />} />

        <Part name="button" note="One button: style primary, secondary, ghost, danger; size sm, md, lg, icon.">
          <Line label="style"><Button>Save</Button><Button variant="secondary">Cancel</Button><Button variant="ghost">Skip</Button><Button variant="danger">Delete</Button></Line>
          <Line label="size"><Button size="sm">Small</Button><Button size="md">Medium</Button><Button size="lg">Large</Button><Button size="icon" aria-label="Add">+</Button></Line>
          <Line label="error"><Button error aria-describedby="b-err">Pay now</Button><span id="b-err" className="gallery-error">The card was refused.</span></Line>
          <Line label="disabled"><Button disabled>Save</Button><Button variant="secondary" disabled>Cancel</Button></Line>
        </Part>

        <Part name="text-field" note="Label, field, help text, error message; one line or many.">
          <div className="gallery-grid">
            <TextField label="Name" help="As it should appear on the page." />
            <TextField label="Email" defaultValue="ana@" error="Type a full email address, for example ana@example.com" />
            <TextField label="Code" disabled defaultValue="AB-12" />
            <TextField label="Note" multiline rows={2} />
          </div>
        </Part>

        <Part name="dropdown" note="A menu of actions from a trigger (Radix DropdownMenu).">
          <Line label="menu">
            <Dropdown>
              <DropdownTrigger>Actions</DropdownTrigger>
              <DropdownContent>
                <DropdownLabel>This item</DropdownLabel>
                <DropdownItem>Rename</DropdownItem>
                <DropdownItem>Copy link</DropdownItem>
                <DropdownItem disabled>Move (no other place)</DropdownItem>
                <DropdownSeparator />
                <DropdownItem error>Delete for good</DropdownItem>
              </DropdownContent>
            </Dropdown>
            <Dropdown><DropdownTrigger error>Pick a list</DropdownTrigger><DropdownContent><DropdownItem>First</DropdownItem></DropdownContent></Dropdown>
            <Dropdown><DropdownTrigger disabled>Actions</DropdownTrigger><DropdownContent><DropdownItem>None</DropdownItem></DropdownContent></Dropdown>
          </Line>
        </Part>

        <Part name="select" note="Pick one value (Radix Select).">
          <div className="gallery-grid">
            <Select label="Size" options={[{ value: "s", label: "Small" }, { value: "m", label: "Medium" }, { value: "l", label: "Large", disabled: true }]} />
            <Select label="Country" options={[{ value: "pt", label: "Portugal" }]} error="Pick the country on your bill." />
            <Select label="Plan" options={[{ value: "a", label: "Basic" }]} defaultValue="a" disabled />
          </div>
        </Part>

        <Part name="checkbox" note="Radix Checkbox with its label.">
          <Line label="states">
            <Checkbox label="Send me the weekly note" defaultChecked />
            <Checkbox label="I agree to the terms" error="Tick this to go on." />
            <Checkbox label="Locked option" disabled defaultChecked />
          </Line>
        </Part>

        <Part name="switch" note="On and off, for a setting that works at once (Radix Switch).">
          <Line label="states">
            <Switch label="Dark mode" defaultChecked />
            <Switch label="Share with the team" error="You need to be an owner to share." />
            <Switch label="Backups" disabled />
          </Line>
        </Part>

        <Part name="tabs" note="Style line or filled (Radix Tabs).">
          <Tabs defaultValue="one">
            <TabList aria-label="Example tabs">
              <Tab value="one">Summary</Tab>
              <Tab value="two" error aria-label="Billing, has an error">Billing</Tab>
              <Tab value="three" disabled>History</Tab>
            </TabList>
            <TabPanel value="one">The summary panel.</TabPanel>
            <TabPanel value="two">The billing panel.</TabPanel>
          </Tabs>
          <Tabs defaultValue="a" variant="filled">
            <TabList aria-label="Filled tabs"><Tab value="a">Day</Tab><Tab value="b">Week</Tab><Tab value="c">Month</Tab></TabList>
          </Tabs>
        </Part>

        <Part name="card" note="Style plain, raised, sunken; pressable with onClick or href.">
          <div className="gallery-grid">
            <Card><p className="gallery-strong">Plain</p><p className="gallery-note">A box that groups things.</p></Card>
            <Card variant="raised"><p className="gallery-strong">Raised</p><p className="gallery-note">Sits a little above.</p></Card>
            <Card variant="sunken"><p className="gallery-strong">Sunken</p><p className="gallery-note">A well under the page.</p></Card>
            <Card onClick={() => undefined} aria-label="Open the report"><p className="gallery-strong">Pressable</p><p className="gallery-note">Tab to it, press Enter.</p></Card>
            <Card error="Could not load this box."><p className="gallery-note">Error state.</p></Card>
            <Card disabled><p className="gallery-strong">Disabled</p><p className="gallery-note">Off for now.</p></Card>
          </div>
        </Part>

        <Part name="table-row" note="Rows in a table that scrolls in its own box; density md or sm; selected.">
          <Table caption="Example rows">
            <TableHead columns={["Name", "Kind", "Size", "Changed"]} />
            <tbody>
              <TableRow onPress={() => undefined} aria-label="Open Report"><TableCell>Report</TableCell><TableCell muted>Document</TableCell><TableCell>2 MB</TableCell><TableCell muted>Today</TableCell></TableRow>
              <TableRow selected><TableCell>Photo</TableCell><TableCell muted>Image</TableCell><TableCell>5 MB</TableCell><TableCell muted>Selected</TableCell></TableRow>
              <TableRow error><TableCell>Upload</TableCell><TableCell muted>File</TableCell><TableCell>0 MB</TableCell><TableCell>Failed: try again</TableCell></TableRow>
              <TableRow disabled><TableCell>Archive</TableCell><TableCell>Folder</TableCell><TableCell>1 GB</TableCell><TableCell>Locked</TableCell></TableRow>
              <TableRow density="sm"><TableCell>Notes</TableCell><TableCell muted>Text</TableCell><TableCell>4 KB</TableCell><TableCell muted>Small row</TableCell></TableRow>
            </tbody>
          </Table>
        </Part>

        <Part name="heading-row" note="Size lg, md, sm; actions drop under the title on a phone.">
          <HeadingRow size="md" title="Section title" description="One line that says what is here." actions={<><Button variant="secondary" size="sm">Export</Button><Button size="sm">New</Button></>} />
          <HeadingRow size="sm" title="With an error" error="This section could not be saved." />
          <HeadingRow size="sm" title="Off for now" description="Turn it on in the settings." disabled />
        </Part>

        <Part name="side-panel" note="Slides in from the side (Radix Dialog). Escape closes it.">
          <Line label="open">
            <SidePanel trigger={<Button variant="secondary">Open panel</Button>} title="Item detail" description="Fields and actions for one item."
              footer={<><Button variant="secondary">Cancel</Button><Button>Save</Button></>}>
              <p className="gallery-note">The panel body.</p>
            </SidePanel>
            <SidePanel trigger={<Button variant="secondary">Open with error</Button>} title="Item detail" error="Could not save. Check your connection and try again.">
              <p className="gallery-note">The panel body.</p>
            </SidePanel>
            <SidePanel trigger={<Button variant="secondary">Open while saving</Button>} title="Saving" disabled footer={<Button disabled>Saving</Button>}>
              <p className="gallery-note">The body is off while it saves.</p>
            </SidePanel>
          </Line>
        </Part>

        <Part name="badge" note="Style neutral, accent, success, warning, error. The word says the state.">
          <Line label="style"><Badge>Draft</Badge><Badge variant="accent">New</Badge><Badge variant="success">Paid</Badge><Badge variant="warning">Late</Badge><Badge variant="error">Failed</Badge></Line>
          <Line label="pressable"><Badge onClick={() => undefined}>Filter: open</Badge><Badge disabled>Off</Badge></Line>
        </Part>

        <Part name="empty-state" note="What an area shows when it has nothing; error is the could-not-load state.">
          <div className="gallery-grid">
            <EmptyState title="No files yet" text="Add the first file to start." action={<Button size="sm">Add a file</Button>} />
            <EmptyState title="Could not load the files" text="Check your connection, then try again." error action={<Button size="sm" variant="secondary">Try again</Button>} />
            <EmptyState title="Uploads are off" text="An owner can turn them on." disabled />
          </div>
        </Part>

        <Part name="big-number" note="A number, its label, and its change in words.">
          <div className="gallery-grid">
            <BigNumber label="Sign-ups" value="1,204" change="up 12% on last week" trend="up" />
            <BigNumber label="Refunds" value="18" change="down 3 on last week" trend="down" />
            <BigNumber label="Open items" value="42" change="same as last week" />
            <BigNumber label="Revenue" error="Could not load. Try again in a minute." />
            <BigNumber label="Last year" value="9,310" change="no new data" disabled />
          </div>
        </Part>

        <Part name="tooltip" note="A short hint on hover or focus (Radix Tooltip). Never the only place for what people need.">
          <Line label="hint">
            <Tooltip text="Copies the link to this page"><Button variant="secondary">Copy link</Button></Tooltip>
            <Tooltip text="This name is taken" error><Button variant="secondary">Check name</Button></Tooltip>
          </Line>
        </Part>

        <h2 className="gallery-recipes">Recipes</h2>
        <p className="gallery-note">Big screens made only of the parts above. Each one is a note in recipes/.</p>
        <Part name="board" note="A row of cards, each a column of smaller cards."><BoardExample /></Part>
        <Part name="dashboard" note="Big numbers over a table."><DashboardExample /></Part>
        <Part name="list and detail" note="A table whose row opens a side panel."><ListDetailExample /></Part>
        <Part name="form" note="Heading row, fields, one primary button."><FormExample /></Part>
      </main>
    </TooltipProvider>
  );
}

createRoot(document.getElementById("root")!).render(<Gallery />);
