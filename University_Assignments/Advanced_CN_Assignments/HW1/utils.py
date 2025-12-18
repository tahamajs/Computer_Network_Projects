import dns.name
import dns.query
import dns.message
import dns.dnssec


def GetRootServerList():
    return [
        "198.41.0.4",
        "199.9.14.201",
        "192.33.4.12",
        "199.7.91.13",
        "192.203.230.10",
        "192.5.5.241",
        "192.112.36.4",
        "198.97.190.53",
        "192.36.148.17",
        "192.58.128.30",
        "193.0.14.129",
        "199.7.83.42",
        "202.12.27.33",
    ]


def SplitDomain(dom):
    domain = dns.name.from_text(dom)
    domainList = str(domain).split(".")
    domainList = domainList[:-1]
    return list(reversed(domainList))


def ParseAdditionalSection(response):
    res = []
    if len(response.additional) > 0:
        for add in response.additional:
            res.append(add[0].to_text())

    return res


def SendUDPQuery(domain, type, toserver):
    try:
        query = dns.message.make_query(domain, type)
        return dns.query.udp(query, toserver, timeout=1)
    except:
        return None


def SendTCPQuery(domain, type, toserver, dnssecflag):
    try:
        query = dns.message.make_query(domain, type, want_dnssec=dnssecflag)
        return dns.query.tcp(query, toserver, timeout=10)
    except:
        return None
