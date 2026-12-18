suppressMessages({library(gnm); library(survival); library(sandwich)})
d <- read.csv("one_dataset.csv"); d$stratum <- factor(d$stratum)
t0 <- Sys.time()
m1 <- gnm(y ~ x, eliminate = stratum, family = poisson, data = d)
m2 <- gnm(y ~ x, eliminate = stratum, family = quasipoisson, data = d)
# individual-level case-crossover: one set per event, all stratum days as referents
ev <- d[rep(seq_len(nrow(d)), d$y), c("stratum","datestr")]
ev$set <- seq_len(nrow(ev))
long <- merge(ev, d[,c("stratum","datestr","x")], by="stratum", suffixes=c("_case",""))
long$case <- as.integer(long$datestr == long$datestr_case)
m3 <- clogit(case ~ x + strata(set), data = long, method = "exact")
m3b <- clogit(case ~ x + strata(set), data = long)  # default Breslow-type approx
# unconditional Poisson with stratum dummies + cluster-robust by year-month
ds <- d[substr(d$ym,1,4) %in% c("2017","2018"),]; ds$stratum <- droplevels(ds$stratum); write.csv(ds,"subset.csv",row.names=FALSE); m4 <- glm(y ~ x + stratum, family = poisson, data = ds)
se_cl <- sqrt(vcovCL(m4, cluster = ~ym, type = "HC1")["x","x"])
cat(sprintf("gnm poisson      b=%.6f se=%.6f\n", coef(m1)["x"], sqrt(vcov(m1)["x","x"])))
cat(sprintf("gnm quasipoisson b=%.6f se=%.6f disp=%.3f\n", coef(m2)["x"], sqrt(vcov(m2)["x","x"]), summary(m2)$dispersion))
cat(sprintf("clogit exact     b=%.6f se=%.6f\n", coef(m3)["x"], sqrt(vcov(m3)["x","x"])))
cat(sprintf("clogit breslow   b=%.6f se=%.6f\n", coef(m3b)["x"], sqrt(vcov(m3b)["x","x"])))
cat(sprintf("glm+dummies      b=%.6f se_model=%.6f se_CL(ym,HC1)=%.6f\n", coef(m4)["x"], sqrt(vcov(m4)["x","x"]), se_cl))
# does vcovCL accept the gnm object?
r <- tryCatch(sqrt(vcovCL(m1, cluster=~ym)["x","x"]), error=function(e) paste("ERROR:", conditionMessage(e)))
cat("vcovCL on gnm-eliminate object:", r, "\n")
cat("elapsed", round(as.numeric(Sys.time()-t0, units="secs"),1), "s\n")
