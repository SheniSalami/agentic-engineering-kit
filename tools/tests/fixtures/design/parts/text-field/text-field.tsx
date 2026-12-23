import * as React from "react";

/** A labelled text field: label, the field, help text, and an error message.
 * Keyboard and screen reader: the browser's own input or textarea. The label is tied
 * to the field; the help text and the error are read out through aria-describedby;
 * an error sets aria-invalid so screen readers say "invalid".
 * Disabled: the browser's `disabled`. */
export type TextFieldProps = Omit<React.InputHTMLAttributes<HTMLInputElement>, "size"> & {
  label: string;
  help?: string;
  error?: string;
  size?: "md" | "lg";
  multiline?: boolean;
  rows?: number;
};

export function TextField({ label, help, error, size = "md", multiline = false, rows = 4, id, className, disabled, ...props }: TextFieldProps) {
  const auto = React.useId();
  const fieldId = id ?? auto;
  const helpId = help ? fieldId + "-help" : undefined;
  const errorId = error ? fieldId + "-error" : undefined;
  const describedBy = [helpId, errorId].filter(Boolean).join(" ") || undefined;
  const shared = {
    id: fieldId,
    className: "part-text-field__input",
    "aria-invalid": error ? true : undefined,
    "aria-describedby": describedBy,
    disabled,
  };
  return (
    <div className={["part-text-field", className].filter(Boolean).join(" ")} data-size={size}
      data-error={error ? "" : undefined} data-disabled={disabled ? "" : undefined}>
      <label className="part-text-field__label" htmlFor={fieldId}>{label}</label>
      {multiline
        ? <textarea rows={rows} {...shared} {...(props as React.TextareaHTMLAttributes<HTMLTextAreaElement>)} />
        : <input {...shared} {...props} />}
      {help ? <p className="part-text-field__help" id={helpId}>{help}</p> : null}
      {error ? <p className="part-text-field__error" id={errorId}>{error}</p> : null}
    </div>
  );
}
