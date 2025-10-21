{{/*
Expand the name of the chart.
*/}}
{{- define "twitter-microservices.name" -}}
{{- default .Chart.Name .Values.nameOverride | trunc 63 | trimSuffix "-" }}
{{- end }}

{{/*
Create a default fully qualified app name.
We truncate at 63 chars because some Kubernetes name fields are limited to this (by the DNS naming spec).
If release name contains chart name it will be used as a full name.
*/}}
{{- define "twitter-microservices.fullname" -}}
{{- if .Values.fullnameOverride }}
{{- .Values.fullnameOverride | trunc 63 | trimSuffix "-" }}
{{- else }}
{{- $name := default .Chart.Name .Values.nameOverride }}
{{- if contains $name .Release.Name }}
{{- .Release.Name | trunc 63 | trimSuffix "-" }}
{{- else }}
{{- printf "%s-%s" .Release.Name $name | trunc 63 | trimSuffix "-" }}
{{- end }}
{{- end }}
{{- end }}

{{/*
Create chart name and version as used by the chart label.
*/}}
{{- define "twitter-microservices.chart" -}}
{{- printf "%s-%s" .Chart.Name .Chart.Version | replace "+" "_" | trunc 63 | trimSuffix "-" }}
{{- end }}

{{/*
Common labels
*/}}
{{- define "twitter-microservices.labels" -}}
helm.sh/chart: {{ include "twitter-microservices.chart" . }}
{{ include "twitter-microservices.selectorLabels" . }}
{{- if .Chart.AppVersion }}
app.kubernetes.io/version: {{ .Chart.AppVersion | quote }}
{{- end }}
app.kubernetes.io/managed-by: {{ .Release.Service }}
{{- end }}

{{/*
Selector labels
*/}}
{{- define "twitter-microservices.selectorLabels" -}}
app.kubernetes.io/name: {{ include "twitter-microservices.name" . }}
app.kubernetes.io/instance: {{ .Release.Name }}
{{- end }}

{{/*
Create the name of the service account to use
*/}}
{{- define "twitter-microservices.serviceAccountName" -}}
{{- if .Values.serviceAccount.create }}
{{- default (include "twitter-microservices.fullname" .) .Values.serviceAccount.name }}
{{- else }}
{{- default "default" .Values.serviceAccount.name }}
{{- end }}
{{- end }}

{{/*
Kafka bootstrap servers
*/}}
{{- define "twitter-microservices.kafka.bootstrapServers" -}}
{{- $replicas := int .Values.kafka.replicas }}
{{- $servers := list }}
{{- range $i := until $replicas }}
{{- $servers = append $servers (printf "kafka-%d.kafka-service:9092" $i) }}
{{- end }}
{{- join "," $servers }}
{{- end }}

{{/*
Zookeeper connect string
*/}}
{{- define "twitter-microservices.zookeeper.connectString" -}}
{{- $replicas := int .Values.kafka.zookeeper.replicas }}
{{- $servers := list }}
{{- range $i := until $replicas }}
{{- $servers = append $servers (printf "zookeeper-%d.zookeeper-service:2181" $i) }}
{{- end }}
{{- join "," $servers }}
{{- end }}