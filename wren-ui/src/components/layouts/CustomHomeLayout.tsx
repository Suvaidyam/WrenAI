import { Layout } from 'antd';
import CustomSiderLayout from '@/components/layouts/CustomSiderLayout';
import PageLoading from '@/components/PageLoading';
import { useWithOnboarding } from '@/hooks/useCheckOnboarding';
import clsx from 'clsx';

const { Content } = Layout;

interface Props {
  children: React.ReactNode;
  loading?: boolean;
  sidebar?: React.ComponentProps<typeof CustomSiderLayout>['sidebar'];
  color?: string;
}

export default function CustomHomeLayout(props: Props) {
  const { loading: fetching } = useWithOnboarding();
  const { children, loading, sidebar, color } = props;
  const pageLoading = fetching || loading;

  return (
    <Layout
      className={clsx('adm-main bg-gray-3', {
        'overflow-hidden': pageLoading,
      })}
    >
      <Content className="adm-content">
        {sidebar ? (
          <CustomSiderLayout loading={loading} color={color} sidebar={sidebar}>
            {children}
          </CustomSiderLayout>
        ) : (
          children
        )}
      </Content>
      <PageLoading visible={pageLoading} />
    </Layout>
  );
}
