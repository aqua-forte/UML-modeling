using System;

namespace UniversitySystem
{
    /// <summary>
    /// Administrative staff member of the university.
    /// </summary>
    public class AdministrativeEmployee : Employee
    {
        public AdministrativeEmployee(int ssNo, string name, string email)
            : base(ssNo, name, email)
        {
        }

        public override string GetRole()
        {
            return "AdministrativeEmployee";
        }

        public void PerformAdminDuty(string task)
        {
            Console.WriteLine("  [Admin] {0} выполняет задачу: {1}", name, task);
        }
    }
}
