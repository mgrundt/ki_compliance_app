"use client";

import { Checkbox } from "@/components/ui/checkbox";
import { Label } from "@/components/ui/input";

type Props = {
  id: string;
  label: string;
  checked: boolean;
  onCheckedChange: (checked: boolean) => void;
  hint?: string;
};

export function CheckboxField({ id, label, checked, onCheckedChange, hint }: Props) {
  return (
    <div className="flex items-start gap-3 rounded-lg border border-transparent px-1 py-2 hover:border-[#d5e0ea] hover:bg-[#f7fafc]">
      <Checkbox
        id={id}
        checked={checked}
        onCheckedChange={(v) => onCheckedChange(v === true)}
        className="mt-1"
      />
      <div className="space-y-1">
        <Label htmlFor={id} className="cursor-pointer leading-snug">
          {label}
        </Label>
        {hint ? <p className="text-xs text-slate-500">{hint}</p> : null}
      </div>
    </div>
  );
}
