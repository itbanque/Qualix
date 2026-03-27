import type { Project } from "./project";

export interface Org {
  id: string;
  name: string;
  description: string | null;
  created_by: string;
  created_at: string;
  projects: Project[];
}
