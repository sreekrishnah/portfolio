// Everything the village says, in one place. Plain data: scene/journey.check.ts reads it too.
import type { IconName } from "../ui/icons";

export type ZoneId = "welcome" | "expertise" | "experience" | "achievements" | "certifications" | "projects" | "contact";

export const PERSONAL = {
  name: "Sritharan Kalimuthu",
  title: "Software Engineer",
  /** The two lines of the header. */
  tagline: ["Building thoughtful, human-centered", "software with AI and cloud."],
  email: "sritharkalimuthu@gmail.com",
  github: "https://github.com/sreekrishnah",
  linkedin: "https://www.linkedin.com/in/sritharan-k/",
};

export type Entry = {
  title: string;
  icon: IconName;
  /** Company, issuer or stack. */
  meta?: string;
  date?: string;
  text?: string;
  /** Screenshot shown instead of the icon. */
  image?: string;
  /** Makes the whole row a link. */
  href?: string;
  live?: string;
  code?: string;
};
export type Pill = { label: string; icon: IconName };
type Block = { title: string; icon: IconName; pills?: Pill[]; entries?: Entry[] };
export type Section = {
  /** Name in the card's header. */
  name: string;
  icon: IconName;
  gold?: boolean;
  /** Read together: "Hi, I'm" / "Sritharan Kalimuthu". */
  lead: string;
  heading: string;
  subheading: string;
  paragraph: string;
  blocks: Block[];
  strip: Array<{ icon: IconName; word: string; caption: string }>;
  /** What the guide says here. */
  guide: string;
};

export const OVERVIEW_GUIDE = "Explore each area of the village, or ask me and I will show you around.";

/** In the order of the journey. */
export const SECTIONS: Record<ZoneId, Section> = {
  welcome: {
    name: "Introduction", icon: "user",
    lead: "Hi, I'm", heading: PERSONAL.name, subheading: PERSONAL.title,
    paragraph: "Building thoughtful, human-centered software with a focus on scalable web applications, AI-powered workflows, and reliable cloud deployments.",
    blocks: [{ title: "My Focus", icon: "goal", pills: [{ label: "Engineering", icon: "code" }, { label: "AI Systems", icon: "layers" }, { label: "Cloud", icon: "cloud" }] }],
    strip: [
      { icon: "laptop", word: "Build", caption: "Scalable Products" },
      { icon: "puzzle", word: "Solve", caption: "Real-world Problems" },
      { icon: "rocket", word: "Explore", caption: "New Technologies" },
    ],
    guide: "Explore my journey, skills, work and achievements across the village.",
  },
  expertise: {
    name: "About & Expertise", icon: "layers",
    lead: "Welcome to the", heading: "Engineering Hub", subheading: "Skills, Tools & Focus",
    paragraph: "Core engineering capabilities and technologies I build with. Passionate about clean architecture, component systems, and solving real-world problems.",
    blocks: [
      {
        title: "What I Do", icon: "goal",
        entries: [
          { title: "Full-Stack Engineering", icon: "code", text: "React, Next.js, TypeScript, Node.js, Express: end-to-end product delivery." },
          { title: "AI & LLM Systems", icon: "ai", text: "Designing conversational agents, prompt pipelines, and AI-assisted UX." },
          { title: "Cloud & DevOps", icon: "cloud", text: "AWS cloud infrastructure, Linux administration, and modern deployment pipelines." },
          { title: "System Architecture", icon: "blocks", text: "Modular component design, state management, and scalable API boundaries." },
        ],
      },
      {
        title: "Tech Stack", icon: "layers",
        pills: [
          { label: "JavaScript", icon: "code" }, { label: "TypeScript", icon: "code" }, { label: "React", icon: "blocks" }, { label: "Next.js", icon: "blocks" }, { label: "Node.js", icon: "server" },
          { label: "Express.js", icon: "server" }, { label: "MongoDB", icon: "database" }, { label: "MySQL", icon: "database" }, { label: "Python", icon: "code" }, { label: "PHP", icon: "code" },
          { label: "Tailwind CSS", icon: "design" }, { label: "Redux", icon: "blocks" }, { label: "AWS", icon: "cloud" }, { label: "Git & GitHub", icon: "git" }, { label: "Linux", icon: "terminal" },
        ],
      },
    ],
    strip: [
      { icon: "laptop", word: "Frontend", caption: "React & Next.js" },
      { icon: "server", word: "Backend", caption: "Node.js & Express" },
      { icon: "cloud", word: "Cloud", caption: "AWS & Linux" },
    ],
    guide: "This is my core stack: React, Next.js, TypeScript, Node.js, AI integrations and AWS.",
  },
  experience: {
    name: "Experience", icon: "briefcase",
    lead: "Walk through the", heading: "Career District", subheading: "Work, Roles & Impact",
    paragraph: "Professional roles, responsibilities, and engineering growth, from foundational web development to shipping AI-powered products.",
    blocks: [{
      title: "My Journey", icon: "milestone",
      entries: [
        { title: "Software Engineer", icon: "ai", date: "2024 — Present", meta: "AI & Full-Stack Product Engineering", text: "Architecting intelligent web applications, AI-powered user experiences, and cloud-deployed systems using Next.js, TypeScript, and modern LLM tooling." },
        { title: "Full-Stack Developer", icon: "code", date: "2023 — 2024", meta: "MERN & Web Applications", text: "Built and shipped production MERN applications including real-time collaborative editors, financial advisory chatbots, and API-driven dashboards." },
        { title: "Foundations & Open Source", icon: "learn", date: "2021 — 2023", meta: "Core Engineering & Learning", text: "Mastered JavaScript, React, relational & NoSQL databases, and collaborative software development through 20+ hands-on projects." },
      ],
    }],
    strip: [
      { icon: "briefcase", word: "1+ Years", caption: "Experience" },
      { icon: "rocket", word: "20+", caption: "Projects" },
      { icon: "git", word: "26", caption: "Repos" },
    ],
    guide: "Follow my engineering path from web foundations to AI-powered products.",
  },
  achievements: {
    name: "Achievements", icon: "laurel", gold: true,
    lead: "Step into the", heading: "Hall of Recognition", subheading: "Recognition & Milestones",
    paragraph: "Highlights, recognitions, and engineering milestones: shipped projects, GitHub milestones, and collaborative engineering honors.",
    blocks: [{
      title: "Milestones", icon: "milestone",
      entries: [
        { title: "20+ Shipped Projects", icon: "rocket", date: "2022 — Present", meta: "Web & AI Engineering", text: "Designed, built, and deployed over 20 full-stack and frontend applications across React, Next.js, and Node.js." },
        { title: "GitHub Pull Shark & YOLO", icon: "pull", date: "2023 — Present", meta: "GitHub Achievements", text: "Recognized for active code contributions and 26+ public repositories spanning TypeScript, JavaScript, and CSS." },
        { title: "Naan Mudhalvan Program", icon: "bank", date: "2023", meta: "Tamil Nadu Government Initiative", text: "Collaborated on an end-to-end Internet Banking platform built under the state technical excellence program." },
        { title: "Frontend Mentor Challenges", icon: "design", date: "Ongoing", meta: "Frontend Mentor", text: "Continuously sharpening responsive UI engineering and accessible component architecture." },
      ],
    }],
    strip: [
      { icon: "rocket", word: "Ship", caption: "20+ Projects" },
      { icon: "github", word: "Contribute", caption: "26+ Public Repos" },
      { icon: "design", word: "Practice", caption: "UI Challenges" },
    ],
    guide: "Here we celebrate 20+ shipped projects, GitHub milestones and collaborative honors.",
  },
  certifications: {
    name: "Certifications", icon: "award", gold: true,
    lead: "Welcome to the", heading: "Learning Academy", subheading: "Credentials & Learning",
    paragraph: "Verified credentials across Cloud, ML, Agile, and Full-Stack from Google, AWS, Coursera, IBM, and Infosys Springboard.",
    blocks: [{
      title: "Credentials", icon: "learn",
      entries: [
        { title: "Agile Project Management", icon: "agile", date: "Aug 2024", meta: "Google", text: "Sprint planning, cross-functional team collaboration, and iterative delivery methodologies." },
        { title: "Cloud Computing", icon: "cloud", date: "Nov 2023", meta: "AWS", text: "Deployed virtual Linux instances on AWS Cloud Management Console for scalable web workloads." },
        { title: "AWS Cloud Technical Essentials", icon: "server", date: "Nov 2023", meta: "Coursera", text: "Core AWS services, cloud architecture principles, compute, storage, and security fundamentals." },
        { title: "Machine Learning", icon: "ai", date: "Jul 2023", meta: "IBM", text: "Trained and evaluated supervised & unsupervised ML models on real-world Kaggle datasets." },
        { title: "Full-Stack Development", icon: "code", date: "Nov 2022", meta: "Infosys Springboard", text: "Comprehensive training across frontend, backend services, databases, and application deployment." },
      ],
    }],
    strip: [
      { icon: "cloud", word: "Cloud", caption: "AWS & Coursera" },
      { icon: "ai", word: "ML", caption: "IBM" },
      { icon: "agile", word: "Agile", caption: "Google" },
    ],
    guide: "Home to my credentials from Google, AWS, IBM, Coursera and Infosys.",
  },
  projects: {
    name: "Projects", icon: "code",
    lead: "Look around the", heading: "Innovation Workshop", subheading: "Solutions & Case Studies",
    paragraph: "Selected systems, AI tools, and full-stack applications, with source code for each and live demos where available.",
    blocks: [{
      title: "Featured Work", icon: "rocket",
      entries: [
        {
          title: "FinChat Bot", icon: "chat", image: "/projects/finchat.webp", meta: "Next.js · Redux · Tailwind CSS",
          text: "AI-powered financial query assistant delivering 24/7 personalized financial guidance with a responsive interface.",
          live: "https://finance-advisor-fjxcb0dwz-sritharankalimuthus-projects.vercel.app/", code: "https://github.com/sreekrishnah/finance-advisory/tree/main",
        },
        {
          title: "Live Markdown Editor", icon: "file", image: "/projects/markdown-editor.webp", meta: "Next.js · Express · MongoDB · Node.js",
          text: "Real-time markdown authoring and instant preview workspace built to streamline developer and writer workflows.",
          live: "https://mrkdwn-edtr-frntnd.vercel.app/", code: "https://github.com/sreekrishnah/mrkdwn-edtr-frntnd",
        },
        {
          title: "Weather Today", icon: "weather", image: "/projects/weather.webp", meta: "Vite · OpenWeather API",
          text: "Global real-time weather forecasting app integrating OpenWeather API for instant worldwide conditions.",
          live: "https://weather-from-openweather.netlify.app/", code: "https://github.com/sreekrishnah/react-practices/tree/main/Weather_App",
        },
        {
          title: "Internet Banking", icon: "bank", image: "/projects/internet-banking.webp", meta: "PHP · MySQL",
          text: "Collaborative digital banking system engineered as part of the Naan Mudhalvan technical program.",
          code: "https://github.com/SritharanKalimuthu/Internet_Banking",
        },
        {
          title: "Exam Enrollment", icon: "learn", meta: "TypeScript · Full-Stack",
          text: "Structured exam registration and enrollment management platform with type-safe workflows.",
          code: "https://github.com/sreekrishnah/exam-enrollment",
        },
      ],
    }],
    strip: [
      { icon: "ai", word: "AI", caption: "Financial Assistant" },
      { icon: "file", word: "Real-time", caption: "Markdown & Weather" },
      { icon: "layers", word: "Full-Stack", caption: "Banking & Exams" },
    ],
    guide: "Inspect live case studies like FinChat Bot and the Live Markdown Editor.",
  },
  contact: {
    name: "Contact", icon: "send",
    lead: "Meet me at the", heading: "Collaboration Point", subheading: "Let's Build Together",
    paragraph: "Open to software engineering roles, AI product collaborations, and interesting technical challenges.",
    blocks: [{
      title: "Get in Touch", icon: "mail",
      entries: [
        { title: "Email", icon: "mail", meta: PERSONAL.email, href: `mailto:${PERSONAL.email}` },
        { title: "LinkedIn", icon: "linkedin", meta: "linkedin.com/in/sritharan-k", href: PERSONAL.linkedin },
        { title: "GitHub", icon: "github", meta: "github.com/sreekrishnah", href: PERSONAL.github },
      ],
    }],
    strip: [
      { icon: "briefcase", word: "Roles", caption: "Software Engineering" },
      { icon: "handshake", word: "Collaborate", caption: "AI Products" },
      { icon: "puzzle", word: "Challenge", caption: "Technical Problems" },
    ],
    guide: "Reach out by email, LinkedIn or GitHub to build something meaningful together.",
  },
};
