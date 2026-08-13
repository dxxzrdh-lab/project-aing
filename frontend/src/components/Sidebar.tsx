import { LayoutGrid, LineChart, BookOpen, Settings, Calculator } from "lucide-react";

const items = [
  { icon: LineChart, label: "Chart" },
  { icon: LayoutGrid, label: "Multi-chart" },
  { icon: BookOpen, label: "Journal" },
  { icon: Calculator, label: "Risk calculator" },
  { icon: Settings, label: "Settings" },
];

export default function Sidebar() {
  return (
    <aside className="flex w-12 flex-col items-center gap-1 border-r border-border bg-surface py-3">
      {items.map(({ icon: Icon, label }, i) => (
        <button
          key={label}
          title={label}
          className={`flex h-9 w-9 items-center justify-center rounded-md transition-colors ${
            i === 0 ? "bg-accent/15 text-accent" : "text-gray-500 hover:bg-white/5 hover:text-gray-200"
          }`}
        >
          <Icon size={18} />
        </button>
      ))}
    </aside>
  );
}
