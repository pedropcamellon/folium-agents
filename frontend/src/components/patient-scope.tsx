import type { ConnectionStatus, PatientProfile } from "@/lib/api";

type PatientScopeProps = {
  status: ConnectionStatus | null;
  profile: PatientProfile | null;
  detailsUnavailable: boolean;
  loading: boolean;
};

export default function PatientScope({
  status,
  profile,
  detailsUnavailable,
  loading,
}: PatientScopeProps) {
  const connected = status?.connected === true;
  const patientName =
    [profile?.givenName, profile?.familyName].filter(Boolean).join(" ") ||
    (connected ? `Patient ${status.patientId}` : "No patient selected");

  return (
    <aside
      className="panel chart-sidebar"
      aria-labelledby="patient-scope-title"
    >
      <h2 id="patient-scope-title">Patient Information</h2>
      {connected ? (
        <>
          <div className="context-row">
            <span>Patient ID</span>
            <strong>{status.patientId}</strong>
          </div>
          <div className="context-row">
            <span>Name</span>
            <strong>{patientName}</strong>
          </div>
          <div className="context-row">
            <span>Date of birth</span>
            <strong>{profile?.birthDate ?? "Not available"}</strong>
          </div>
          {detailsUnavailable && (
            <p className="muted" role="status">
              Patient details are not available for this connection.
            </p>
          )}
        </>
      ) : loading ? (
        <p className="muted" role="status">
          Restoring patient context...
        </p>
      ) : (
        <p className="muted">
          Launch from Epic to start a read-only conversation for a patient.
        </p>
      )}
    </aside>
  );
}
