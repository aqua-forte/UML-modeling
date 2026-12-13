using System;
using System.Collections.Generic;
using System.Text;

namespace UniversitySystem
{
    public class Program
    {
        private static University university;
        private static List<ResearchAssociate> allAssociates = new List<ResearchAssociate>();
        private static List<Project> allProjects = new List<Project>();
        private static List<Course> allCourses = new List<Course>();

        public static void Main(string[] args)
        {
            Console.OutputEncoding = Encoding.UTF8;
            Console.InputEncoding = Encoding.UTF8;

            bool demoMode = args != null && args.Length > 0 && args[0] == "--demo";
            if (demoMode)
            {
                RunDemoScenario();
                return;
            }

            SeedInitialData();
            RunInteractiveMenu();
        }

        private static void SeedInitialData()
        {
            university = new University("Воронежский государственный университет (ВГУ)");
            AdministrativeEmployee admin = new AdministrativeEmployee(1001, "Иванова Е.С.", "ivanova@vsu.ru");
            Lecturer dean = new Lecturer(1002, "Крыловецкий А.А.", "dean@cs.vsu.ru", "Компьютерное зрение");
            Faculty fkn = new Faculty("Факультет компьютерных наук (ФКН)", dean);
            university.AddFaculty(fkn);

            Institute pis = fkn.CreateInstitute("Кафедра программирования и информационных технологий", "Университетская пл., 1");
            Institute itu = fkn.CreateInstitute("Кафедра информационных технологий управления", "Университетская пл., 1");

            Lecturer vl = new Lecturer(1003, "Власов С.В.", "vlasov@cs.vsu.ru", "Проектирование ИС");
            ResearchAssociate petrov = new ResearchAssociate(1004, "Петров И.В.", "petrov@cs.vsu.ru", "Интеллектуальный анализ данных");

            dean.AttachToInstitute(pis);
            vl.AttachToInstitute(pis);
            petrov.AttachToInstitute(itu);

            allAssociates.Add(dean);
            allAssociates.Add(vl);
            allAssociates.Add(petrov);

            Course mispis = new Course(101, "Моделирование и проектирование ИС", 4.0f);
            Course oop = new Course(102, "Объектно-ориентированное программирование", 3.5f);
            allCourses.Add(mispis);
            allCourses.Add(oop);

            vl.AssignCourse(mispis);
            dean.AssignCourse(oop);

            Project uisProj = new Project("Университетская ИС (МИСПИС)", new DateTime(2026, 9, 1), new DateTime(2027, 6, 30));
            allProjects.Add(uisProj);

            vl.JoinProject(uisProj, 120);
            petrov.JoinProject(uisProj, 180);
            uisProj.StartProject();
            admin.PerformAdminDuty("Регистрация проектного приказа в базе университета");
        }

        private static void RunDemoScenario()
        {
            Console.WriteLine(">>> Запуск демонстрационного сценария работы УИС <<<");
            SeedInitialData();

            Console.WriteLine("\n[Шаг 1] Ввод нового научного сотрудника и прикрепление к кафедре...");
            Faculty fkn = university.FindFaculty("Факультет компьютерных наук (ФКН)");
            List<Institute> insts = fkn.GetInstitutes();
            Lecturer newLecturer = new Lecturer(1005, "Сидорова А.М.", "sidorova@cs.vsu.ru", "Системный анализ");
            newLecturer.AttachToInstitute(insts[0]);
            allAssociates.Add(newLecturer);

            Console.WriteLine("[Шаг 2] Назначение нового преподавателя на учебный курс...");
            Course umlCourse = new Course(103, "UML-моделирование систем", 2.5f);
            allCourses.Add(umlCourse);
            newLecturer.AssignCourse(umlCourse);

            Console.WriteLine("[Шаг 3] Создание проекта и распределение часов участия...");
            Project aiLab = new Project("Аналитика учебной нагрузки", new DateTime(2026, 10, 1), new DateTime(2027, 3, 1));
            allProjects.Add(aiLab);
            newLecturer.JoinProject(aiLab, 90);
            aiLab.StartProject();

            Console.WriteLine("[Шаг 4] Итоговый отчет по структуре университета и нагрузке НПС:");
            university.PrintStructure();

            Console.WriteLine("\n[Проверка инвариантов]");
            Console.WriteLine("  Всего сотрудников (Employee.counter): {0}", Employee.GetTotalEmployeesCount());
            Console.WriteLine("  Суммарные часы проекта \"{0}\": {1} ч (Статус: {2})",
                allProjects[0].name, allProjects[0].GetTotalHours(), allProjects[0].status);
            aiLab.CompleteProject();
            Console.WriteLine("  Проект \"{0}\" переведен в статус: {1}", aiLab.name, aiLab.status);
        }

        private static void RunInteractiveMenu()
        {
            while (true)
            {
                Console.WriteLine("\n--- МЕНЮ УНИВЕРСИТЕТСКОЙ ИНФОРМАЦИОННОЙ СИСТЕМЫ ---");
                Console.WriteLine("1. Показать структуру университета и отчет по НПС");
                Console.WriteLine("2. Добавить научного сотрудника / преподавателя");
                Console.WriteLine("3. Назначить сотрудника на проект");
                Console.WriteLine("4. Назначить преподавателя на курс");
                Console.WriteLine("5. Добавить новый факультет и кафедру");
                Console.WriteLine("0. Выход");
                Console.Write("Выберите действие: ");

                string choice = Console.ReadLine();
                if (choice == "0" || choice == null) break;

                switch (choice.Trim())
                {
                    case "1":
                        university.PrintStructure();
                        break;
                    case "2":
                        InteractiveAddAssociate();
                        break;
                    case "3":
                        InteractiveJoinProject();
                        break;
                    case "4":
                        InteractiveAssignCourse();
                        break;
                    case "5":
                        InteractiveAddFaculty();
                        break;
                    default:
                        Console.WriteLine("Неизвестная команда.");
                        break;
                }
            }
        }

        private static void InteractiveAddAssociate()
        {
            Console.Write("Введите табельный код (SSN, число): ");
            int ssNo = int.Parse(Console.ReadLine());
            Console.Write("Введите ФИО: ");
            string name = Console.ReadLine();
            Console.Write("Введите email: ");
            string email = Console.ReadLine();
            Console.Write("Область исследований: ");
            string field = Console.ReadLine();
            Console.Write("Является преподавателем? (y/n): ");
            string isLect = Console.ReadLine();

            ResearchAssociate ra = (isLect != null && isLect.Trim().ToLower() == "y")
                ? new Lecturer(ssNo, name, email, field)
                : new ResearchAssociate(ssNo, name, email, field);

            List<Faculty> facs = university.GetFaculties();
            if (facs.Count > 0 && facs[0].GetInstitutes().Count > 0)
            {
                ra.AttachToInstitute(facs[0].GetInstitutes()[0]);
            }
            allAssociates.Add(ra);
            Console.WriteLine("Сотрудник добавлен. Всего сотрудников: {0}", Employee.counter);
        }

        private static void InteractiveJoinProject()
        {
            if (allAssociates.Count == 0 || allProjects.Count == 0) return;
            for (int i = 0; i < allAssociates.Count; i++)
                Console.WriteLine("{0}. {1}", i + 1, allAssociates[i].name);
            Console.Write("Выберите сотрудника (номер): ");
            int aIdx = int.Parse(Console.ReadLine()) - 1;

            for (int i = 0; i < allProjects.Count; i++)
                Console.WriteLine("{0}. {1}", i + 1, allProjects[i].name);
            Console.Write("Выберите проект (номер): ");
            int pIdx = int.Parse(Console.ReadLine()) - 1;

            Console.Write("Количество часов: ");
            int hrs = int.Parse(Console.ReadLine());

            allAssociates[aIdx].JoinProject(allProjects[pIdx], hrs);
            Console.WriteLine("Сотрудник назначен на проект.");
        }

        private static void InteractiveAssignCourse()
        {
            List<Lecturer> lects = new List<Lecturer>();
            foreach (ResearchAssociate ra in allAssociates)
            {
                Lecturer l = ra as Lecturer;
                if (l != null) lects.Add(l);
            }
            if (lects.Count == 0 || allCourses.Count == 0) return;

            for (int i = 0; i < lects.Count; i++)
                Console.WriteLine("{0}. {1}", i + 1, lects[i].name);
            Console.Write("Выберите преподавателя (номер): ");
            int lIdx = int.Parse(Console.ReadLine()) - 1;

            for (int i = 0; i < allCourses.Count; i++)
                Console.WriteLine("{0}. {1}", i + 1, allCourses[i].name);
            Console.Write("Выберите курс (номер): ");
            int cIdx = int.Parse(Console.ReadLine()) - 1;

            lects[lIdx].AssignCourse(allCourses[cIdx]);
            Console.WriteLine("Курс назначен преподавателю.");
        }

        private static void InteractiveAddFaculty()
        {
            Console.Write("Название факультета: ");
            string fName = Console.ReadLine();
            Console.Write("ФИО декана: ");
            string dName = Console.ReadLine();
            AdministrativeEmployee dean = new AdministrativeEmployee(1000 + Employee.counter + 1, dName, "dean@vsu.ru");
            Faculty fac = new Faculty(fName, dean);
            Console.Write("Название первой кафедры: ");
            string iName = Console.ReadLine();
            Console.Write("Адрес кафедры: ");
            string iAddr = Console.ReadLine();
            fac.CreateInstitute(iName, iAddr);
            university.AddFaculty(fac);
            Console.WriteLine("Факультет и кафедра добавлены.");
        }
    }
}
