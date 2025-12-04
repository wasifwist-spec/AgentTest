"use client";

import Link from "next/link";
import {
  DocumentTextIcon,
  ClipboardDocumentListIcon,
  AcademicCapIcon,
  DocumentCheckIcon,
  BeakerIcon,
  BookOpenIcon,
  CalculatorIcon,
  ChartBarIcon,
  ChatBubbleBottomCenterTextIcon,
  ClipboardIcon,
  CodeBracketIcon,
  CogIcon,
  CubeIcon,
  GlobeAltIcon,
  LightBulbIcon,
  PencilIcon,
  PresentationChartLineIcon,
  RocketLaunchIcon,
  SparklesIcon,
  StarIcon
} from "@heroicons/react/24/outline";

interface Module {
  id: string;
  name: string;
  description: string;
  icon: React.ComponentType<React.SVGProps<SVGSVGElement>>;
  href: string;
  available: boolean;
}

const modules: Module[] = [
  {
    id: "worksheet",
    name: "Worksheet Generator",
    description: "Create comprehensive worksheets with fill-in-the-blank, multiple choice, and open-ended questions",
    icon: DocumentTextIcon,
    href: "/worksheet",
    available: true,
  },
  {
    id: "lesson-plan",
    name: "Lesson Plan Generator",
    description: "Create comprehensive lesson plans with objectives, activities, assessments, and more",
    icon: ClipboardDocumentListIcon,
    href: "/lesson-plan",
    available: true,
  },
  {
    id: "writing-feedback",
    name: "Writing Feedback",
    description: "Generate detailed feedback on student writing with strengths, areas for improvement, and recommendations",
    icon: DocumentCheckIcon,
    href: "/writing-feedback",
    available: true,
  },
  {
    id: "presentation",
    name: "Presentation Generator",
    description: "Create engaging presentation slides with learning objectives, content, and speaker notes",
    icon: PresentationChartLineIcon,
    href: "/presentation",
    available: true,
  },
  {
    id: "rubric",
    name: "Rubric Generator",
    description: "Generate comprehensive assessment rubrics with criteria and performance levels",
    icon: ChartBarIcon,
    href: "/rubric",
    available: true,
  },
  {
    id: "text-rewriter",
    name: "Text Rewriter",
    description: "Improve and rewrite text based on specific criteria and target audience",
    icon: PencilIcon,
    href: "/text-rewriter",
    available: true,
  },
  {
    id: "report-card-comment",
    name: "Report Card Comments",
    description: "Generate personalized, constructive report card comments for students",
    icon: ChatBubbleBottomCenterTextIcon,
    href: "/report-card-comment",
    available: true,
  },
  {
    id: "module-8",
    name: "Module 8",
    description: "Description for module 8",
    icon: ChartBarIcon,
    href: "/module-8",
    available: false,
  },
  {
    id: "module-9",
    name: "Module 9",
    description: "Description for module 9",
    icon: ChatBubbleBottomCenterTextIcon,
    href: "/module-9",
    available: false,
  },
  {
    id: "module-10",
    name: "Module 10",
    description: "Description for module 10",
    icon: ClipboardIcon,
    href: "/module-10",
    available: false,
  },
  {
    id: "module-11",
    name: "Module 11",
    description: "Description for module 11",
    icon: CodeBracketIcon,
    href: "/module-11",
    available: false,
  },
  {
    id: "module-12",
    name: "Module 12",
    description: "Description for module 12",
    icon: CogIcon,
    href: "/module-12",
    available: false,
  },
  {
    id: "module-13",
    name: "Module 13",
    description: "Description for module 13",
    icon: CubeIcon,
    href: "/module-13",
    available: false,
  },
  {
    id: "module-14",
    name: "Module 14",
    description: "Description for module 14",
    icon: GlobeAltIcon,
    href: "/module-14",
    available: false,
  },
  {
    id: "module-15",
    name: "Module 15",
    description: "Description for module 15",
    icon: LightBulbIcon,
    href: "/module-15",
    available: false,
  },
  {
    id: "module-16",
    name: "Module 16",
    description: "Description for module 16",
    icon: PencilIcon,
    href: "/module-16",
    available: false,
  },
  {
    id: "module-17",
    name: "Module 17",
    description: "Description for module 17",
    icon: PresentationChartLineIcon,
    href: "/module-17",
    available: false,
  },
  {
    id: "module-18",
    name: "Module 18",
    description: "Description for module 18",
    icon: RocketLaunchIcon,
    href: "/module-18",
    available: false,
  },
  {
    id: "module-19",
    name: "Module 19",
    description: "Description for module 19",
    icon: SparklesIcon,
    href: "/module-19",
    available: false,
  },
  {
    id: "module-20",
    name: "Module 20",
    description: "Description for module 20",
    icon: StarIcon,
    href: "/module-20",
    available: false,
  },
];

export default function Home() {
  return (
    <div className="min-h-screen bg-white dark:bg-gray-900">
      <div className="container mx-auto px-4 py-12">
        {/* Header */}
        <div className="text-center mb-12">
          <h1 className="text-5xl font-bold text-gray-900 dark:text-white mb-4">
            EdAI Educator Portal
          </h1>
          <p className="text-xl text-gray-600 dark:text-gray-300 mb-2">
            AI-powered educational content generation platform
          </p>
          <p className="text-base text-gray-500 dark:text-gray-400">
            Select a module below to get started
          </p>
        </div>

        {/* Module Grid */}
        <div className="max-w-7xl mx-auto">
          <div className="grid grid-cols-1 md:grid-cols-3 lg:grid-cols-4 gap-4">
            {modules.map((module) => {
              const Icon = module.icon;

              if (module.available) {
                return (
                  <Link
                    key={module.id}
                    href={module.href}
                    className="group bg-gray-50 dark:bg-gray-800 rounded-lg shadow hover:shadow-lg transition-all duration-200 p-6 border border-gray-200 dark:border-gray-700 hover:border-blue-500"
                  >
                    <div className="flex flex-col items-center text-center space-y-3">
                      <div className="p-3 bg-blue-100 dark:bg-blue-900 rounded-lg group-hover:bg-blue-200 dark:group-hover:bg-blue-800 transition-colors">
                        <Icon className="h-8 w-8 text-blue-600 dark:text-blue-400" />
                      </div>
                      <h3 className="text-lg font-semibold text-gray-900 dark:text-white group-hover:text-blue-600 dark:group-hover:text-blue-400">
                        {module.name}
                      </h3>
                      <p className="text-sm text-gray-600 dark:text-gray-300 line-clamp-2">
                        {module.description}
                      </p>
                    </div>
                  </Link>
                );
              } else {
                return (
                  <div
                    key={module.id}
                    className="bg-gray-50 dark:bg-gray-800 rounded-lg shadow p-6 border border-gray-200 dark:border-gray-700 opacity-50 cursor-not-allowed"
                  >
                    <div className="flex flex-col items-center text-center space-y-3">
                      <div className="p-3 bg-gray-100 dark:bg-gray-700 rounded-lg">
                        <Icon className="h-8 w-8 text-gray-400 dark:text-gray-500" />
                      </div>
                      <div className="space-y-1">
                        <h3 className="text-lg font-semibold text-gray-500 dark:text-gray-400">
                          {module.name}
                        </h3>
                        <span className="inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium bg-gray-200 dark:bg-gray-700 text-gray-600 dark:text-gray-400">
                          Coming Soon
                        </span>
                      </div>
                      <p className="text-sm text-gray-500 dark:text-gray-400 line-clamp-2">
                        {module.description}
                      </p>
                    </div>
                  </div>
                );
              }
            })}
          </div>
        </div>

        {/* Footer Info */}
        <div className="mt-12 text-center">
          <p className="text-gray-500 dark:text-gray-400 text-sm">
            Click on any available module to start generating educational content
          </p>
        </div>
      </div>
    </div>
  );
}
