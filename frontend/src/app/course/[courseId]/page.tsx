import Workspace from "@/components/Workspace";

export default async function CoursePage({
  params,
}: {
  params: Promise<{ courseId: string }>;
}) {
  const { courseId } = await params;
  return <Workspace courseId={courseId} />;
}
