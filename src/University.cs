using System;
using System.Collections.Generic;

namespace UniversitySystem
{
    /// <summary>
    /// Root University entity composed of Faculties.
    /// </summary>
    public class University
    {
        public string name { get; set; }
        private List<Faculty> faculties;

        public University(string name)
        {
            this.name = name;
            this.faculties = new List<Faculty>();
        }

        public void AddFaculty(Faculty faculty)
        {
            if (faculty != null && !faculties.Contains(faculty))
            {
                faculties.Add(faculty);
            }
        }

        public Faculty FindFaculty(string facultyName)
        {
            foreach (Faculty f in faculties)
            {
                if (string.Equals(f.name, facultyName, StringComparison.OrdinalIgnoreCase))
                {
                    return f;
                }
            }
            return null;
        }

        public List<Faculty> GetFaculties()
        {
            return new List<Faculty>(faculties);
        }

        public void PrintStructure()
        {
            Console.WriteLine("=================================================================");
            Console.WriteLine("УНИВЕРСИТЕТ: {0}", name);
            Console.WriteLine("Всего зарегистрировано сотрудников (Employee.counter): {0}", Employee.counter);
            Console.WriteLine("Количество факультетов: {0}", faculties.Count);
            Console.WriteLine("=================================================================");
            foreach (Faculty f in faculties)
            {
                f.PrintFacultyReport();
            }
        }
    }
}
