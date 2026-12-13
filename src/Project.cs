using System;
using System.Collections.Generic;

namespace UniversitySystem
{
    public enum ProjectStatus
    {
        Planned,
        Active,
        Completed,
        Cancelled
    }

    /// <summary>
    /// Research project with start/end dates, lifecycle status, and staff participations.
    /// </summary>
    public class Project
    {
        public string name { get; set; }
        public DateTime start { get; set; }
        public DateTime end { get; set; }
        public ProjectStatus status { get; private set; }
        private List<Participation> participations;

        public Project(string name, DateTime start, DateTime end)
        {
            this.name = name;
            this.start = start;
            this.end = end;
            this.status = ProjectStatus.Planned;
            this.participations = new List<Participation>();
        }

        public void AddParticipation(Participation participation)
        {
            if (participation != null && !participations.Contains(participation))
            {
                participations.Add(participation);
            }
        }

        public void StartProject()
        {
            if (status == ProjectStatus.Planned && participations.Count > 0)
            {
                status = ProjectStatus.Active;
            }
        }

        public void CompleteProject()
        {
            if (status == ProjectStatus.Active)
            {
                status = ProjectStatus.Completed;
            }
        }

        public void CancelProject()
        {
            if (status == ProjectStatus.Planned || status == ProjectStatus.Active)
            {
                status = ProjectStatus.Cancelled;
            }
        }

        public int GetTotalHours()
        {
            int total = 0;
            foreach (Participation p in participations)
            {
                total += p.hours;
            }
            return total;
        }

        public List<Participation> GetParticipations()
        {
            return new List<Participation>(participations);
        }
    }
}
