using System;

namespace UniversitySystem
{
    /// <summary>
    /// Association class connecting ResearchAssociate and Project with allocated hours.
    /// </summary>
    public class Participation
    {
        public int hours { get; private set; }
        public ResearchAssociate associate { get; private set; }
        public Project project { get; private set; }

        public Participation(ResearchAssociate associate, Project project, int hours)
        {
            this.associate = associate;
            this.project = project;
            this.hours = hours;
        }

        public void UpdateHours(int newHours)
        {
            if (newHours > 0)
            {
                this.hours = newHours;
            }
        }
    }
}
