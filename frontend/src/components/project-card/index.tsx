import { useEffect, useRef, useState } from "react";
import type { Project } from "../../models";
import "./styles.css";

interface ProjectCardProps {
  project: Project;
  onDelete: (project: Project) => void;
  onEdit: (project: Project) => void;
}

function formatDate(value: string) {
  return new Intl.DateTimeFormat("en", {
    month: "short",
    day: "numeric",
    year: "numeric",
  }).format(new Date(value));
}

export function ProjectCard({ project, onDelete, onEdit }: ProjectCardProps) {
  const [menuOpen, setMenuOpen] = useState(false);
  const cardRef = useRef<HTMLElement | null>(null);

  useEffect(() => {
    function handleClickOutside(event: MouseEvent) {
      if (!cardRef.current?.contains(event.target as Node)) {
        setMenuOpen(false);
      }
    }

    if (!menuOpen) {
      return;
    }

    document.addEventListener("mousedown", handleClickOutside);
    return () => {
      document.removeEventListener("mousedown", handleClickOutside);
    };
  }, [menuOpen]);

  return (
    <article className="project-card" ref={cardRef}>
      <div className="project-card__header">
        <span className="project-card__date">{formatDate(project.created_at)}</span>
        <div className="project-card__menu">
          <button
            aria-expanded={menuOpen}
            aria-label={`Open actions for ${project.name}`}
            className="project-card__menu-button"
            onClick={() => setMenuOpen((current) => !current)}
            type="button"
          >
            ...
          </button>

          {menuOpen ? (
            <div className="project-card__menu-dropdown">
              <button
                className="project-card__menu-item"
                onClick={() => {
                  setMenuOpen(false);
                  onEdit(project);
                }}
                type="button"
              >
                Edit
              </button>
              <button
                className="project-card__menu-item project-card__menu-item--danger"
                onClick={() => {
                  setMenuOpen(false);
                  onDelete(project);
                }}
                type="button"
              >
                Delete
              </button>
            </div>
          ) : null}
        </div>
      </div>
      <h3>{project.name}</h3>
      <p>{project.description ?? "No project description yet."}</p>
    </article>
  );
}
