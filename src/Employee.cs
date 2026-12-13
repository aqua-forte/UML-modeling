using System;

namespace UniversitySystem
{
    /// <summary>
    /// Abstract base class representing a university employee.
    /// </summary>
    public abstract class Employee
    {
        public static int counter = 0;

        public int ssNo { get; private set; }
        public string name { get; set; }
        public string email { get; set; }

        protected Employee(int ssNo, string name, string email)
        {
            this.ssNo = ssNo;
            this.name = name;
            this.email = email;
            counter++;
        }

        public static int GetTotalEmployeesCount()
        {
            return counter;
        }

        public virtual string GetInfo()
        {
            return string.Format("[{0}] {1} (SSN: {2}, Email: {3})", GetRole(), name, ssNo, email);
        }

        public abstract string GetRole();

        public override string ToString()
        {
            return GetInfo();
        }
    }
}
