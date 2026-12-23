import * as React from "react";
import * as S from "@radix-ui/react-select";

/** Pick one value from a list.
 * Keyboard and screen reader: Radix Select (Enter, Space or the arrows open it; arrows
 * move; Enter picks; Escape closes; typing jumps to a match). The label is tied to the
 * trigger; an error sets aria-invalid and is read through aria-describedby.
 * Disabled: `disabled` on the whole select or on one option. */
export type SelectOption = { value: string; label: string; disabled?: boolean };
export type SelectProps = {
  label: string;
  options: SelectOption[];
  value?: string;
  defaultValue?: string;
  onValueChange?: (value: string) => void;
  placeholder?: string;
  help?: string;
  error?: string;
  disabled?: boolean;
  size?: "md" | "lg";
  id?: string;
  open?: boolean;
  defaultOpen?: boolean;
  onOpenChange?: (open: boolean) => void;
};

export function Select({ label, options, placeholder = "Choose one", help, error, disabled, size = "md", id, ...rest }: SelectProps) {
  const auto = React.useId();
  const triggerId = id ?? auto;
  const helpId = help ? triggerId + "-help" : undefined;
  const errorId = error ? triggerId + "-error" : undefined;
  return (
    <div className="part-select" data-size={size} data-error={error ? "" : undefined} data-disabled={disabled ? "" : undefined}>
      <label className="part-select__label" htmlFor={triggerId}>{label}</label>
      <S.Root disabled={disabled} {...rest}>
        <S.Trigger id={triggerId} className="part-select__trigger" aria-invalid={error ? true : undefined}
          aria-describedby={[helpId, errorId].filter(Boolean).join(" ") || undefined}>
          <S.Value placeholder={placeholder} />
          <S.Icon className="part-select__icon" aria-hidden>
            <svg width="12" height="12" viewBox="0 0 12 12" fill="none"><path d="M2 4l4 4 4-4" stroke="currentColor" strokeWidth="1.5" /></svg>
          </S.Icon>
        </S.Trigger>
        <S.Portal>
          <S.Content className="part-select__list" position="popper" sideOffset={6}>
            <S.Viewport>
              {options.map((o) => (
                <S.Item key={o.value} value={o.value} disabled={o.disabled} className="part-select__option">
                  <S.ItemText>{o.label}</S.ItemText>
                  <S.ItemIndicator className="part-select__check" aria-hidden>
                    <svg width="12" height="12" viewBox="0 0 12 12" fill="none"><path d="M2 6l3 3 5-6" stroke="currentColor" strokeWidth="1.5" /></svg>
                  </S.ItemIndicator>
                </S.Item>
              ))}
            </S.Viewport>
          </S.Content>
        </S.Portal>
      </S.Root>
      {help ? <p className="part-select__help" id={helpId}>{help}</p> : null}
      {error ? <p className="part-select__error" id={errorId}>{error}</p> : null}
    </div>
  );
}
