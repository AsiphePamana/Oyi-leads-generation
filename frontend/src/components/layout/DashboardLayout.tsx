import React from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import { useAuth } from '../../contexts/AuthContext';
import { Button } from '../ui/Button';
import { 
  Users, 
  Building2, 
  UserPlus, 
  Settings, 
  LogOut,
  Home,
  Mail,
  FileText,
  Send,
  Shield,
  Package,
  Activity,
  Clock,
  BarChart3,
  Zap,
  CheckSquare,
  Calendar,
  RefreshCw
} from 'lucide-react';

interface DashboardLayoutProps {
  children: React.ReactNode;
}

export const DashboardLayout: React.FC<DashboardLayoutProps> = ({ children }) => {
  const { user, logout } = useAuth();
  const location = useLocation();
  const navigate = useNavigate();

  // Different navigation for Super Admin
  const superAdminNavigation = [
    { name: 'Dashboard', href: '/super-admin/dashboard', icon: Home },
    { name: 'Package Management', href: '/super-admin/packages', icon: Package },
    { name: 'Package Requests', href: '/super-admin/package-requests', icon: CheckSquare },
    { name: 'API Usage', href: '/super-admin/api-usage', icon: Activity },
    { name: 'Trial Management', href: '/super-admin/trials', icon: Clock },
    { name: 'Super Admin Invites', href: '/super-admin/invites', icon: Shield },
    { name: 'System Stats', href: '/super-admin/stats', icon: BarChart3 },
    { name: 'All Users', href: '/super-admin/users', icon: Users },
    { name: 'Profile', href: '/settings', icon: Settings },
  ];

  const regularNavigation = [
    { name: 'Dashboard', href: '/dashboard', icon: Home },
    { name: 'Leads', href: '/leads', icon: Users },
    { name: 'Lead Generation', href: '/leads/generate', icon: Zap },
    { name: 'Templates', href: '/templates', icon: FileText },
    { name: 'Campaigns', href: '/campaigns', icon: Send },
    { name: 'Follow-ups', href: '/followups', icon: RefreshCw },
    { name: 'Meetings', href: '/meetings', icon: Calendar },
    { name: 'Organizations', href: '/organizations', icon: Building2 },
    { name: 'Profile', href: '/settings', icon: Settings },
  ];

  const navigation = user?.role === 'super_admin' ? superAdminNavigation : regularNavigation;

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Sidebar */}
      <div className="fixed inset-y-0 left-0 z-50 w-64 bg-white shadow-lg">
        <div className="flex h-16 items-center justify-center border-b border-gray-200">
          <h1 className="text-xl font-bold text-gray-900">Oyi Lead Generator</h1>
        </div>
        
        <nav className="mt-8 px-4">
          <ul className="space-y-2">
            {navigation.map((item) => {
              const Icon = item.icon;
              const isActive = location.pathname === item.href;
              
              return (
                <li key={item.name}>
                  <Link
                    to={item.href}
                    className={`flex items-center px-4 py-2 text-sm font-medium rounded-md transition-colors ${
                      isActive
                        ? 'bg-primary text-primary-foreground'
                        : 'text-gray-700 hover:bg-gray-100 hover:text-gray-900'
                    }`}
                  >
                    <Icon className="mr-3 h-5 w-5" />
                    {item.name}
                  </Link>
                </li>
              );
            })}
          </ul>
        </nav>
        
        {/* User info and logout */}
        <div className="absolute bottom-0 left-0 right-0 p-4 border-t border-gray-200">
          <div className="flex items-center justify-between">
            <div className="flex items-center">
              <div className="h-8 w-8 rounded-full bg-primary flex items-center justify-center">
                <span className="text-sm font-medium text-primary-foreground">
                  {user?.first_name?.[0] || user?.email[0].toUpperCase()}
                </span>
              </div>
              <div className="ml-3">
                <p className="text-sm font-medium text-gray-700">
                  {user?.first_name && user?.last_name 
                    ? `${user.first_name} ${user.last_name}`
                    : user?.email
                  }
                </p>
                <p className="text-xs text-gray-500">{user?.role}</p>
              </div>
            </div>
            <Button
              variant="ghost"
              size="icon"
              onClick={handleLogout}
              className="h-8 w-8"
            >
              <LogOut className="h-4 w-4" />
            </Button>
          </div>
        </div>
      </div>

      {/* Main content */}
      <div className="pl-64">
        <main className="py-8">
          <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
            {children}
          </div>
        </main>
      </div>
    </div>
  );
};
