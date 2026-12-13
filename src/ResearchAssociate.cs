using System;
using System.Collections.Generic;

namespace UniversitySystem
{
    /// <summary>
    /// Research associate attached to one or more institutes and participating in projects.
    /// </summary>
    public class ResearchAssociate : Employee
    {
        public string fieldOfStudy { get; set; }
        private List<Institute> institutes;
        private List<Participation> participations;

        public ResearchAssociate(int ssNo, string name, string email, string fieldOfStudy)
            : base(ssNo, name, email)
        {
            this.fieldOfStudy = fieldOfStudy;
            this.institutes = new List<Institute>();
            this.participations = new List<Participation>();
        }

        public override string GetRole()
        {
            return "ResearchAssociate";
        }

        public override string GetInfo()
        {
            return string.Format("{0}, Область исследований: {1}", base.GetInfo(), fieldOfStudy);
        }

        public void AttachToInstitute(Institute institute)
        {
            if (institute != null && !institutes.Contains(institute))
            {
                institutes.Add(institute);
                institute.AddResearchAssociate(this);
            }
        }

        public List<Institute> GetInstitutes()
        {
            return new List<Institute>(institutes);
        }

        public Participation JoinProject(Project project, int hours)
        {
            if (project == null)
            {
                throw new ArgumentNullException("project");
            }
            if (hours <= 0)
            {
                throw new ArgumentException("Hours must be positive.");
            }

            foreach (Participation existing in participations)
            {
                if (existing.project == project)
                {
                    existing.UpdateHours(existing.hours + hours);
                    return existing;
                }
            }

            Participation participation = new Participation(this, project, hours);
            participations.Add(participation);
            project.AddParticipation(participation);
            return participation;
        }

        public List<Participation> GetParticipations()
        {
            return new List<Participation>(participations);
        }

        public int GetTotalProjectHours()
        {
            int total = 0;
            foreach (Participation p in participations)
            {
                total += p.hours;
            }
            return total;
        }
    }
}
