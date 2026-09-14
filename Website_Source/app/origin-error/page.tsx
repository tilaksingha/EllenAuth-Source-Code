import OriginError from "../../components/OriginError";

export const metadata = {
  title: "ELLEN AUTH | Origin Error",
  description: "Web server is down — ELLEN AUTH origin error 521. API not returning connection.",
};

export default function Page() {
  return <OriginError />;
}
