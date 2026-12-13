using System;
using System.Collections.Generic;

namespace UniversitySystem
{
    /// <summary>
    /// Lecturer (a ResearchAssociate who also teaches academic courses).
    /// </summary>
    public class Lecturer : ResearchAssociate
    {
        private List<Course> courses;

        public Lecturer(int ssNo, string name, string email, string fieldOfStudy)
            : base(ssNo, name, email, fieldOfStudy)
        {
            this.courses = new List<Course>();
        }

        public override string GetRole()
        {
            return "Lecturer";
        }

        public void AssignCourse(Course course)
        {
            if (course != null && !courses.Contains(course))
            {
                courses.Add(course);
                course.AddLecturer(this);
            }
        }

        public void RemoveCourse(Course course)
        {
            if (course != null && courses.Contains(course))
            {
                courses.Remove(course);
            }
        }

        public List<Course> GetCourses()
        {
            return new List<Course>(courses);
        }

        public float GetTeachingLoadHours()
        {
            float sum = 0.0f;
            foreach (Course c in courses)
            {
                sum += c.hours;
            }
            return sum;
        }
    }
}
