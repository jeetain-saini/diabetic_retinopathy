import { AppSidebar } from "@/components/app-sidebar";
import { Topbar } from "@/components/topbar";
import { CommandMenu } from "@/components/command-menu";
import { ShortcutsProvider } from "@/components/shortcuts-provider";

export default function DashboardLayout({ children }: { children: React.ReactNode }) {
  return (
    <div className="flex min-h-screen">
      <AppSidebar />
      <div className="flex min-w-0 flex-1 flex-col">
        <Topbar />
        <main className="flex-1 p-4 lg:p-6">
          <div className="mx-auto max-w-7xl space-y-5">{children}</div>
        </main>
      </div>
      <CommandMenu />
      <ShortcutsProvider />
    </div>
  );
}
