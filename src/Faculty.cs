using System;
using System.Collections.Generic;

namespace UniversitySystem
{
    /// <summary>
    /// University faculty led by a Dean and composed of Institutes (departments).
    /// </summary>
    public class Faculty
    {
        public string name { get; set; }
        public Employee dean { get; set; }
        private List<Institute> institutes;

        public Faculty(string name, Employee dean)
        {
            this.name = name;
            this.dean = dean;
            this.institutes = new List<Institute>();
        }

        public void SetDean(Employee newDean)
        {
            this.dean = newDean;
        }

        public Institute CreateInstitute(string instituteName, string address)
        {
            Institute inst = new Institute(instituteName, address);
            institutes.Add(inst);
            return inst;
        }

        public List<Institute> GetInstitutes()
        {
            return new List<Institute>(institutes);
        }

        public void PrintFacultyReport()
        {
            string deanName = dean != null ? dean.name : "Не назначен";
            Console.WriteLine("\nФакультет: {0} | Декан: {1}", name, deanName);
            foreach (Institute inst in institutes)
            {
                Console.WriteLine("  Кафедра: {0} (Адрес: {1})", inst.name, inst.address);
                List<ResearchAssociate> staff = inst.GetResearchAssociates();
                if (staff.Count == 0)
                {
                    Console.WriteLine("    - Научные сотрудники не прикреплены");
                }
                foreach (ResearchAssociate ra in staff)
                {
                    Console.WriteLine("    * {0}", ra.GetInfo());
                    foreach (Participation p in ra.GetParticipations())
                    {
                        Console.WriteLine("        -> Проект: \"{0}\" [{1}] | Часы: {2} | Сроки: {3:yyyy-MM-dd} .. {4:yyyy-MM-dd}",
                            p.project.name, p.project.status, p.hours, p.project.start, p.project.end);
                    }
                    Lecturer lect = ra as Lecturer;
                    if (lect != null)
                    {
                        foreach (Course c in lect.GetCourses())
                        {
                            Console.WriteLine("        -> Ведет курс #{0}: \"{1}\" ({2:F1} ч/нед)", c.id, c.name, c.hours);
                        }
                        Console.WriteLine("        -> Итого учебная нагрузка: {0:F1} ч/нед | Проектная нагрузка: {1} ч",
                            lect.GetTeachingLoadHours(), lect.GetTotalProjectHours());
                    }
                    else if (ra.GetTotalProjectHours() > 0)
                    {
                        Console.WriteLine("        -> Итого проектная нагрузка: {0} ч", ra.GetTotalProjectHours());
                    }
                }
            }
        }
    }
}
