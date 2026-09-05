import { PublicBooking } from "@/components/public-booking";

type EstablishmentPageProps = { params: { slug: string } };

export default function EstablishmentPage({ params }: EstablishmentPageProps) {
  return <PublicBooking slug={params.slug} />;
}