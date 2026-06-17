import { PageHeader } from "@/components/page-header";
import { ScanWorkbench } from "@/components/scan-workbench";

export default function NewScanPage() {
  return (
    <>
      <PageHeader
        title="New scan"
        subtitle="Upload a fundus image to run the multi-agent diabetic retinopathy analysis."
      />
      <ScanWorkbench />
    </>
  );
}
