using System;
using System.Collections.Generic;

namespace UniversitySystem
{
    /// <summary>
    /// Department (Institute) aggregating ResearchAssociates.
    /// </summary>
    public class Institute
    {
        public string name { get; set; }
        public string address { get; set; }
        private List<ResearchAssociate> researchAssociates;

        public Institute(string name, string address)
        {
            this.name = name;
            this.address = address;
            this.researchAssociates = new List<ResearchAssociate>();
        }

        public void AddResearchAssociate(ResearchAssociate associate)
        {
            if (associate != null && !researchAssociates.Contains(associate))
            {
                researchAssociates.Add(associate);
                if (!associate.GetInstitutes().Contains(this))
                {
                    associate.AttachToInstitute(this);
                }
            }
        }

        public ResearchAssociate FindAssociateBySsNo(int ssNo)
        {
            foreach (ResearchAssociate ra in researchAssociates)
            {
                if (ra.ssNo == ssNo)
                {
                    return ra;
                }
            }
            return null;
        }

        public List<ResearchAssociate> GetResearchAssociates()
        {
            return new List<ResearchAssociate>(researchAssociates);
        }
    }
}
