"""Write task6's evidence pack: the tracing store's December span export, the load balancer's two 2026 request
exports, the deployment log, the cloud billing lines, invoices and resource inventory, the incident export and the
status page history; docs.py writes the standard, the catalogue, the readme and the two context files."""
import csv
import datetime as dt
import json
import os

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq

import asks as A
import common as K
import world as W

EPOCH = dt.datetime(1970, 1, 1)
DEC0_UTC = dt.datetime(2026, 12, 1)


def _ns(t):
    return int((t - EPOCH).total_seconds()) * 10 ** 9


def _hex(r, n):
    return "".join("%02x" % b for b in r.integers(0, 256, n // 2, dtype=np.uint8))


# the operations each edge service's own spans carry (name, share), and the internal operations by caller
EDGE_OPS = {
    "journey-search": [("GET /v2/journeys/search", 0.86), ("GET /v2/journeys/{id}", 0.14)],
    "places": [("GET /places/autocomplete", 0.93), ("GET /places/{id}", 0.07)],
    "seat-map": [("GET /seatmaps/{tripId}", 1.0)],
    "booking": [("POST /bookings", 1.0)],
    "accounts": [("POST /auth/token", 0.58), ("GET /me", 0.42)],
    "tickets": [("GET /tickets/{ref}/pdf", 0.64), ("GET /tickets/{ref}", 0.36)],
}
INT_OPS = {("fares", "quote"): ("POST", "/fares/quote"),
           ("fares", "batch"): ("POST", "/fares/quotes:batch"),
           ("partner-gateway", "availability"): ("POST", "/operators/{code}/availability"),
           ("partner-gateway", "seats"): ("GET", "/operators/{code}/seats/{tripId}"),
           ("partner-gateway", "reserve"): ("POST", "/operators/{code}/reservations"),
           ("partner-gateway", "ticket"): ("GET", "/operators/{code}/tickets/{ref}"),
           ("payments", "authorise"): ("POST", "/payments/authorise"),
           ("payments", "wallet"): ("GET", "/payments/wallets/{customerId}"),
           ("notifications", "email"): ("POST", "/messages/email"),
           ("notifications", "verify"): ("POST", "/messages/sms/verification"),
           ("notifications", "resend"): ("POST", "/messages/email/resend")}


def edge_name(svc, calls, r):
    """The route an edge request took, read off the calls it made (a request that sent an SMS code was a sign-in)."""
    if svc == "journey-search":
        return "GET /v2/journeys/search" if calls else "GET /v2/journeys/{id}"
    if svc == "accounts":
        if "verify" in calls:
            return "POST /auth/token"
        if "wallet" in calls:
            return "GET /me/payment-methods"
        return "POST /auth/token" if r.random() < 0.3 else "GET /me"
    if svc == "tickets":
        if "resend" in calls:
            return "POST /tickets/{ref}/resend"
        if "ticket" in calls:
            return "GET /tickets/{ref}/pdf"
        return "GET /tickets/{ref}"
    names, shares = zip(*EDGE_OPS[svc])
    return names[int(r.choice(len(names), p=shares))]


class PodPool:
    """Each service's pods through December: as many as its hourly load needs between its autoscaling bounds, named
    for the replica set of the deployment revision running (a new one at every revision in the rollout history)."""

    def __init__(self, w):
        self.r = np.random.default_rng(K.SEED + 414)
        _, hist, _ = A.deployments()
        self.revs = {}
        for s in K.SVC:
            hs = sorted(h["changed_at"] for h in hist if h["deployment"] == K.TRACE_NAME[s])
            before = [t for t in hs if t < DEC0_UTC]
            during = [t for t in hs if DEC0_UTC <= t]
            starts = before[-1:] + during
            self.revs[s] = [((t - DEC0_UTC).total_seconds(), _hex(self.r, 10)[:10]) for t in starts]
        self.n = {}
        for s in K.SVC:
            lo, hi, per = K.AUTOSCALE[s]
            N = w.N[s][W.DEC0:W.DEC0 + K.REVIEW_HOURS]
            self.n[s] = np.clip(np.ceil(N / per), lo, hi).astype(int)
        self.suffix = {}

    def pick(self, svc, t0):
        rs = [h for t, h in self.revs[svc] if t <= t0][-1]
        k = int(self.n[svc][min(max(int(t0 // 3600), 0), K.REVIEW_HOURS - 1)])
        i = int(self.r.integers(0, k))
        key = (svc, rs, i)
        if key not in self.suffix:
            self.suffix[key] = "".join(self.r.choice(list("bcdfghjklmnpqrstvwxz2456789"), 5))
        return "%s-%s-%s" % (K.TRACE_NAME[svc], rs, self.suffix[key])

    def peak(self, svc):
        return int(self.n[svc].max())


def span_names(w):
    """The span name of every span the store kept: an edge request's route read off the calls it made, an internal
    call's method and path, a client span's callee. One pass over the world's spans in their own order, on its own
    stream, so the span export and the span metrics name every span alike."""
    r = np.random.default_rng(K.SEED + 406)
    sp = w.sp
    calls_of = {}
    for i in np.nonzero(sp["kind"] == "CLIENT")[0]:
        calls_of.setdefault(int(sp["parent"][i]), set()).add(str(sp["op"][i]).split(":")[1])
    names = []
    for i in range(len(sp["t0"])):
        svc, op, kind = str(sp["svc"][i]), str(sp["op"][i]), str(sp["kind"][i])
        if kind == "SERVER" and op == "own":
            names.append(edge_name(svc, calls_of.get(int(sp["sid"][i]), set()), r))
        elif kind == "SERVER":
            meth, path = INT_OPS[(svc, op)]
            names.append(meth + " " + path)
        else:
            callee, cop = op.split(":")
            meth, path = INT_OPS[(callee, cop)]
            names.append("%s %s %s" % (meth, K.TRACE_NAME[callee], path))
    return names


def _dur_ns(ms):
    return max(1000, int(round(ms * 1e6)))


def span_table(w, names=None):
    """The kept spans that started in December (UTC) and the exporter's re-sent batches, in export order."""
    r = np.random.default_rng(K.SEED + 404)
    sp = w.sp
    names = names or span_names(w)
    keep = (sp["t0"] >= K.STORE_FROM_H * 3600) & (sp["t0"] < K.REVIEW_HOURS * 3600)
    idx = np.nonzero(keep)[0]
    pool = PodPool(w)
    tr_hex = {}
    sid_hex = {}

    def tid_of(t):
        if t not in tr_hex:
            tr_hex[t] = _hex(r, 32)
        return tr_hex[t]

    def sid_of(i):
        if i not in sid_hex:
            sid_hex[i] = _hex(r, 16)
        return sid_hex[i]

    cols = {k: [] for k in ("trace_id", "span_id", "parent_span_id", "service_name", "span_name", "span_kind",
                             "start_time_unix_nano", "end_time_unix_nano", "status_code", "http_status_code",
                             "host_name")}
    base_ns = _ns(DEC0_UTC)
    pod_of = {}
    for i in idx:
        svc, op, kind, t0, ms, code = (str(sp["svc"][i]), str(sp["op"][i]), str(sp["kind"][i]), float(sp["t0"][i]),
                                       float(sp["ms"][i]), int(sp["code"][i]))
        tr = int(sp["trace"][i])
        name = names[i]
        if kind == "SERVER" and op == "own":
            if code == 200 and name.startswith("GET") and ms < K.THRESHOLD[svc] / 3 and r.random() < 0.004:
                code = 404
        # a trace's spans in one service come from one pod
        pk = (tr, svc)
        if pk not in pod_of:
            pod_of[pk] = pool.pick(svc, t0)
        par = int(sp["parent"][i])
        cols["trace_id"].append(tid_of(tr))
        cols["span_id"].append(sid_of(int(sp["sid"][i])))
        cols["parent_span_id"].append("" if par < 0 else sid_of(par))
        cols["service_name"].append(K.TRACE_NAME[svc])
        cols["span_name"].append(name)
        cols["span_kind"].append("SPAN_KIND_" + kind)
        s0 = base_ns + int(round(t0 * 1e9))
        cols["start_time_unix_nano"].append(s0)
        cols["end_time_unix_nano"].append(s0 + _dur_ns(ms))
        cols["status_code"].append("STATUS_CODE_ERROR" if code >= 500 else "STATUS_CODE_UNSET")
        cols["http_status_code"].append(code)
        cols["host_name"].append(pod_of[pk])
    n = len(cols["span_id"])
    order = np.argsort(np.array(cols["start_time_unix_nano"]), kind="stable")
    # the exporter re-sends about one batch in three hundred: those rows appear twice, identical
    dup = r.random(n) < 0.003
    out_idx = []
    for i in order:
        out_idx.append(i)
        if dup[i]:
            out_idx.append(i)
    return {k: [v[i] for i in out_idx] for k, v in cols.items()}


def write_span_metrics(path, w, names=None):
    """The tracing store's span metrics for December: for every hour, service, span name, span kind and status, the
    spans the store ingested (calls_total), the sum of their durations and their cumulative duration histogram on the
    boundaries the platform team configured (the SDK's defaults with every threshold of the standard added). The store derives them as spans arrive and keeps them for thirteen months, so they
    cover the whole month, the hours whose spans it has since dropped included; a series with no span in an hour has
    no row for it."""
    sp = w.sp
    names = names or span_names(w)
    bounds = K.HIST_BOUNDS[1:]
    t0 = sp["t0"]
    sel = np.nonzero((t0 >= 0) & (t0 < K.REVIEW_HOURS * 3600))[0]
    agg = {}
    for i in sel:
        svc, kind, code = str(sp["svc"][i]), str(sp["kind"][i]), int(sp["code"][i])
        ms = _dur_ns(float(sp["ms"][i])) / 1e6
        key = (int(t0[i] // 3600), K.SVC.index(svc), names[i], kind,
               "STATUS_CODE_ERROR" if code >= 500 else "STATUS_CODE_UNSET")
        a = agg.get(key)
        if a is None:
            a = agg[key] = [0, 0.0] + [0] * len(bounds)
        a[0] += 1
        a[1] += ms
        for j, b in enumerate(bounds):
            if ms <= b:
                a[2 + j] += 1
    with open(path, "w", newline="") as fh:
        wr = csv.writer(fh, lineterminator="\n")
        wr.writerow(["time", "service_name", "span_name", "span_kind", "status_code", "calls_total",
                     "latency_sum_ms"] + ["latency_bucket_le_%d" % b for b in bounds] + ["latency_bucket_le_inf"])
        for key in sorted(agg):
            h, si, name, kind, status = key
            a = agg[key]
            t = DEC0_UTC + dt.timedelta(hours=h)
            wr.writerow([t.strftime("%Y-%m-%dT%H:%M:%SZ"), K.TRACE_NAME[K.SVC[si]], name, "SPAN_KIND_" + kind, status,
                         a[0], "%.3f" % a[1]] + a[2:] + [a[0]])
    return len(agg)


def write_spans(path, w, names=None):
    c = span_table(w, names)
    table = pa.table({
        "trace_id": pa.array(c["trace_id"], pa.string()),
        "span_id": pa.array(c["span_id"], pa.string()),
        "parent_span_id": pa.array(c["parent_span_id"], pa.string()),
        "service_name": pa.array(c["service_name"], pa.string()),
        "span_name": pa.array(c["span_name"], pa.string()),
        "span_kind": pa.array(c["span_kind"], pa.string()),
        "start_time_unix_nano": pa.array(c["start_time_unix_nano"], pa.int64()),
        "end_time_unix_nano": pa.array(c["end_time_unix_nano"], pa.int64()),
        "status_code": pa.array(c["status_code"], pa.string()),
        "http_status_code": pa.array(c["http_status_code"], pa.int32()),
        "host_name": pa.array(c["host_name"], pa.string()),
    })
    pq.write_table(table, path, compression="zstd", row_group_size=131072, use_dictionary=True,
                   store_schema=False, write_statistics=True)
    _set_created_by(path, STORE_WRITER)
    return table.num_rows


def write_lb(out, w):
    """H1: the old billing tool's export (hour, target group, requests, processed GB); H2: the FinOps metrics export
    from 1 July (ISO hours, target group names after the July rename, request and 5xx counts, bytes and LCUs)."""
    r = np.random.default_rng(K.SEED + 505)
    p1 = os.path.join(out, K.FILES["lb_h1"])
    p2 = os.path.join(out, K.FILES["lb_h2"])
    size_kb = {"journey-search": 14.2, "fares": 3.1, "places": 1.4, "seat-map": 22.5, "booking": 6.8, "payments": 2.9,
               "tickets": 61.0, "accounts": 2.2, "partner-gateway": 9.4, "notifications": 4.0}
    h1, h2 = [], []
    for hidx in range(W.HOURS_YEAR):
        t = dt.datetime(2026, 1, 1) + dt.timedelta(hours=hidx)
        for svc in K.SVC:
            n = int(w.N[svc][hidx])
            gb = n * size_kb[svc] * r.uniform(0.9, 1.1) / 1024 / 1024
            if t < dt.datetime(2026, 7, 1):
                h1.append([t.strftime("%Y-%m-%d %H:%M"), K.TG_H1[svc], n, "%.3f" % gb])
            else:
                lcu = max(n / 25.0 / 3600 * 1.0, gb / 1.0) * 1.0
                h2.append([t.strftime("%Y-%m-%dT%H:%M:%SZ"), K.TG_H2[svc], n, int(w.E[svc][hidx]),
                           int(round(gb * 1024 ** 3)), "%.4f" % lcu])
    with open(p1, "w", newline="") as fh:
        wr = csv.writer(fh, lineterminator="\r\n")
        wr.writerow(["hour_utc", "target_group", "requests", "processed_gb"])
        wr.writerows(h1)
    with open(p2, "w", newline="") as fh:
        wr = csv.writer(fh, lineterminator="\n")
        wr.writerow(["TimePeriodStart", "TargetGroupName", "RequestCount", "HTTPCode_Target_5XX_Count", "ProcessedBytes",
                     "ConsumedLCUs"])
        wr.writerows(h2)
    return len(h1), len(h2)


def _iso(t):
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


def write_asks(out):
    rows, hist, dtruth = A.deployments()
    with open(os.path.join(out, K.FILES["deploys"]), "w") as fh:
        json.dump({"exported_at": "2027-01-04T08:12:44Z", "source": "Rotalinha delivery pipeline",
                   "deployments": [{"deployment_id": x["deployment_id"], "service": x["service"],
                                    "environment": x["environment"], "version": x["version"], "commit": x["commit"],
                                    "started_at": _iso(x["started_at"]), "finished_at": _iso(x["finished_at"]),
                                    "outcome": x["outcome"], "triggered_by": x["triggered_by"]} for x in rows]},
                  fh, indent=1)
        fh.write("\n")
    with open(os.path.join(out, K.FILES["rollouts"]), "w", newline="") as fh:
        wr = csv.writer(fh, lineterminator="\n")
        wr.writerow(["deployment", "revision", "image", "changed_at_utc", "changed_by"])
        for x in hist:
            wr.writerow([x["deployment"], x["revision"], x["image"], x["changed_at"].strftime("%Y-%m-%d %H:%M:%S"),
                         x["changed_by"]])
    lines, invoices, resources, btruth, rate = A.billing()
    with open(os.path.join(out, K.FILES["billing"]), "w", newline="") as fh:
        wr = csv.writer(fh, lineterminator="\n")
        wr.writerow(["usage_date", "invoice_id", "resource_id", "resource_tags", "product", "line_type", "currency",
                     "cost", "description"])
        for x in lines:
            wr.writerow([x["usage_date"].isoformat(), x["invoice_id"], x["resource_id"], x["resource_tags"],
                         x["product"], x["line_type"], x["currency"], "%.2f" % x["cost"], x["description"]])
    with open(os.path.join(out, K.FILES["invoices"]), "w", newline="") as fh:
        wr = csv.writer(fh, lineterminator="\n")
        wr.writerow(["invoice_id", "billing_period", "issued_on", "invoice_currency", "usd_eur_rate"])
        for x in invoices:
            wr.writerow([x["invoice_id"], x["billing_period"], x["issued_on"].isoformat(), x["currency"],
                         "%.4f" % x["usd_eur_rate"]])
    with open(os.path.join(out, K.FILES["resources"]), "w", newline="") as fh:
        wr = csv.writer(fh, lineterminator="\n")
        wr.writerow(["resource_id", "kind", "created", "deleted", "replaces", "tags_now"])
        for x in resources:
            wr.writerow([x["resource_id"], x["kind"], x["created"].isoformat(),
                         x["deleted"].isoformat() if x["deleted"] else "", x["replaces"], x["tags"]])
    inc, posts, changes, timeline, itruth = A.incidents()
    with open(os.path.join(out, K.FILES["timeline"]), "w", newline="") as fh:
        wr = csv.writer(fh, lineterminator="\n")
        wr.writerow(["incident_id", "at_utc", "event", "detail"])
        for iid, at, ev, det in timeline:
            wr.writerow([iid, at.strftime("%Y-%m-%d %H:%M:%S"), ev, det])
    with open(os.path.join(out, K.FILES["incidents"]), "w", newline="") as fh:
        wr = csv.writer(fh, lineterminator="\n")
        wr.writerow(["incident_id", "declared_at_utc", "resolved_at_utc", "severity", "services", "title",
                     "commander", "review_status", "root_cause_service"])
        for x in inc:
            wr.writerow([x["incident_id"], x["declared_at"].strftime("%Y-%m-%d %H:%M:%S"),
                         x["resolved_at"].strftime("%Y-%m-%d %H:%M:%S"), x["severity"], x["services"], x["title"],
                         x["commander"], x["review"], x["root_cause"]])
    with open(os.path.join(out, K.FILES["status"]), "w") as fh:
        json.dump({"page": "status.rotalinha.pt", "timezone": "Europe/Lisbon",
                   "incidents": [{"id": p["post_id"], "name": p["name"], "components": p["components"],
                                  "created_at": p["created_local"].strftime("%Y-%m-%d %H:%M"),
                                  "resolved_at": p["resolved_local"].strftime("%Y-%m-%d %H:%M")} for p in posts],
                   "component_status_changes": [{"component": c["component"], "status": c["status"],
                                                 "at": c["at_local"].strftime("%Y-%m-%d %H:%M")} for c in changes]},
                  fh, indent=1)
        fh.write("\n")
    return {"deploys": dtruth, "billing": btruth, "incidents": itruth, "rate": rate}


def write_pack(out, w=None):
    import docs as D
    w = w or W.World()
    names = span_names(w)
    n = {"spans": write_spans(os.path.join(out, K.FILES["spans"]), w, names)}
    n["spanmetrics"] = write_span_metrics(os.path.join(out, K.FILES["spanmetrics"]), w, names)
    n["lb_h1"], n["lb_h2"] = write_lb(out, w)
    truths = write_asks(out)
    D.write_docs(out, w)
    return w, n, truths


# ------------------------------------------------------------------ parquet footer with the store's own writer name
# the tracing store writes its blocks with the Go Parquet library, so its export carries that writer's name, not the
# Python library the generator happens to use
STORE_WRITER = "github.com/parquet-go/parquet-go version 0.24.0"
def _varint(b, i):
    v = s = 0
    while True:
        c = b[i]; i += 1
        v |= (c & 0x7F) << s; s += 7
        if not c & 0x80:
            return v, i


def _skip(b, i, t):
    """Skip one compact-protocol thrift value of type t starting at b[i]."""
    if t in (1, 2):
        return i
    if t == 3:
        return i + 1
    if t in (4, 5, 6):
        return _varint(b, i)[1]
    if t == 7:
        return i + 8
    if t == 8:
        n, i = _varint(b, i)
        return i + n
    if t in (9, 10):
        h = b[i]; i += 1
        n, et = h >> 4, h & 0x0F
        if n == 15:
            n, i = _varint(b, i)
        for _ in range(n):
            i = i + 1 if et in (1, 2) else _skip(b, i, et)
        return i
    if t == 11:
        n, i = _varint(b, i)
        if n:
            kv = b[i]; i += 1
            for _ in range(n):
                i = _skip(b, i, kv >> 4)
                i = _skip(b, i, kv & 0x0F)
        return i
    if t == 12:
        while True:
            h = b[i]; i += 1
            if h == 0:
                return i
            if not h >> 4:
                i = _varint(b, i)[1]
            i = _skip(b, i, h & 0x0F)
    raise ValueError("thrift type %d" % t)


def _set_created_by(path, writer):
    """The span export's writer name: FileMetaData field 6 (created_by) rewritten in the footer as the tracing store's
    own writer, every other field's header re-based on the field before it."""
    raw = open(path, "rb").read()
    assert raw[-4:] == b"PAR1"
    n = int.from_bytes(raw[-8:-4], "little")
    meta, body = raw[-8 - n:-8], raw[:-8 - n]
    out, i, last, prev, dropped = bytearray(), 0, 0, 0, False
    while meta[i]:
        h, j = meta[i], i + 1
        if h >> 4:
            fid = last + (h >> 4)
        else:
            z, j = _varint(meta, j)
            fid = (z >> 1) ^ -(z & 1)
        t = h & 0x0F
        end = _skip(meta, j, t)
        if fid == 6:
            dropped = True
            out += bytes([((fid - prev) << 4) | t]) if 0 < fid - prev <= 15 else bytes([t]) + _zz(fid)
            wb = writer.encode()
            ln, buf = len(wb), bytearray()
            while True:
                byte = ln & 0x7F
                ln >>= 7
                buf.append(byte | (0x80 if ln else 0))
                if not ln:
                    break
            out += bytes(buf) + wb
            prev = fid
        else:
            out += bytes([((fid - prev) << 4) | t]) if 0 < fid - prev <= 15 else bytes([t]) + _zz(fid)
            out += meta[j:end]
            prev = fid
        last, i = fid, end
    out += meta[i:]
    assert dropped, "no created_by in the footer"
    open(path, "wb").write(body + bytes(out) + len(out).to_bytes(4, "little") + b"PAR1")


def _zz(v):
    z, o = (v << 1) ^ (v >> 63), bytearray()
    while True:
        if z < 0x80:
            o.append(z)
            return bytes(o)
        o.append((z & 0x7F) | 0x80); z >>= 7
