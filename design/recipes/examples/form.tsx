import * as React from "react";
import { Button, Checkbox, HeadingRow, Select, Switch, TextField } from "../../parts";

export function FormExample() {
  const [email, setEmail] = React.useState("");
  const [tried, setTried] = React.useState(false);
  const error = tried && !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email) ? "Type an email address, for example ana@example.com" : undefined;
  return (
    <form className="recipe recipe-form" noValidate onSubmit={(e) => { e.preventDefault(); setTried(true); }}>
      <HeadingRow title="New contact" size="md" description="Fields with no mark are needed." />
      <TextField label="Name" autoComplete="name" />
      <TextField label="Email" type="email" autoComplete="email" value={email} onChange={(e) => setEmail(e.target.value)}
        onBlur={() => setTried(true)} error={error} help="We send one email to say hello." />
      <Select label="Team" options={[{ value: "design", label: "Design" }, { value: "sales", label: "Sales" }, { value: "support", label: "Support" }]} />
      <TextField label="Note (optional)" multiline rows={3} />
      <Checkbox label="Send the welcome email" defaultChecked />
      <Switch label="Show on the team page" />
      <div className="recipe-actions"><Button type="submit">Save</Button><Button variant="ghost">Cancel</Button></div>
    </form>
  );
}
