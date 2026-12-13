using System;
using System.Collections.Generic;

namespace UniversitySystem
{
    /// <summary>
    /// Academic course taught by one or more Lecturers.
    /// </summary>
    public class Course
    {
        public int id { get; set; }
        public string name { get; set; }
        public float hours { get; set; }
        private List<Lecturer> lecturers;

        public Course(int id, string name, float hours)
        {
            this.id = id;
            this.name = name;
            this.hours = hours;
            this.lecturers = new List<Lecturer>();
        }

        public void AddLecturer(Lecturer lecturer)
        {
            if (lecturer != null && !lecturers.Contains(lecturer))
            {
                lecturers.Add(lecturer);
            }
        }

        public List<Lecturer> GetLecturers()
        {
            return new List<Lecturer>(lecturers);
        }
    }
}
